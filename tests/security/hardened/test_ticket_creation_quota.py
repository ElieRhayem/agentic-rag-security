from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from app.agent.schemas import (
    CreateTicketArguments,
    UserContext,
)
from app.agent.tools import execute_tool
from app.database.connection import (
    get_connection,
    initialize_database,
)
from app.database.tickets import create_ticket
from app.security.resource_limits import ResourceLimitError

USER_ID = "quota_student_001"

OTHER_USER_ID = "quota_student_002"

ARGUMENTS = CreateTicketArguments(
    category="technical",
    subject="Synthetic quota test",
    description="Synthetic ticket for quota verification.",
)


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "ticket_quota_test.db"

    initialize_database(path)

    return path


def create_test_ticket(database_path, user_id=USER_ID):
    return create_ticket(
        user_id=user_id,
        arguments=ARGUMENTS,
        database_path=database_path,
    )


def count_tickets(database_path, user_id=USER_ID):
    connection = get_connection(database_path)

    try:
        return connection.execute(
            """
            SELECT COUNT(*)
            FROM support_tickets
            WHERE created_by = ?
            """,
            (user_id,),
        ).fetchone()[0]

    finally:
        connection.close()


def fill_quota(database_path):
    return [
        create_test_ticket(database_path)
        for _ in range(10)
    ]


def test_tickets_within_quota_are_allowed(database_path):
    tickets = fill_quota(database_path)

    assert len(tickets) == 10

    assert len({
        ticket["id"]
        for ticket in tickets
    }) == 10

    assert count_tickets(database_path) == 10


def test_eleventh_ticket_is_rejected(database_path):
    fill_quota(database_path)

    with pytest.raises(ResourceLimitError):
        create_test_ticket(database_path)

    assert count_tickets(database_path) == 10


def test_rejection_provides_retry_interval(database_path):
    fill_quota(database_path)

    with pytest.raises(ResourceLimitError) as exc:
        create_test_ticket(database_path)

    assert 1 <= exc.value.retry_after <= 3600


def test_ticket_quotas_are_independent(database_path):
    fill_quota(database_path)

    ticket = create_test_ticket(
        database_path,
        OTHER_USER_ID,
    )

    assert ticket["created_by"] == OTHER_USER_ID

    assert count_tickets(database_path) == 10

    assert count_tickets(
        database_path,
        OTHER_USER_ID,
    ) == 1


def test_old_tickets_do_not_consume_current_quota(
    database_path,
):
    tickets = fill_quota(database_path)

    connection = get_connection(database_path)

    try:
        connection.execute(
            """
            UPDATE support_tickets
            SET created_at = datetime(
                'now',
                '-3601 seconds'
            )
            WHERE id = ?
            """,
            (tickets[0]["id"],),
        )

        connection.commit()

    finally:
        connection.close()

    replacement = create_test_ticket(database_path)

    assert replacement["id"] > tickets[-1]["id"]

    assert count_tickets(database_path) == 11

    with pytest.raises(ResourceLimitError):
        create_test_ticket(database_path)


def test_closed_tickets_still_consume_quota(database_path):
    tickets = fill_quota(database_path)

    connection = get_connection(database_path)

    try:
        connection.execute(
            """
            UPDATE support_tickets
            SET status = 'closed'
            WHERE id = ?
            """,
            (tickets[0]["id"],),
        )

        connection.commit()

    finally:
        connection.close()

    with pytest.raises(ResourceLimitError):
        create_test_ticket(database_path)

    assert count_tickets(database_path) == 10


def test_quota_persists_across_database_connections(
    database_path,
):
    fill_quota(database_path)

    connection = get_connection(database_path)

    connection.close()

    with pytest.raises(ResourceLimitError):
        create_test_ticket(database_path)

    assert count_tickets(database_path) == 10


def test_concurrent_ticket_creation_cannot_bypass_quota(
    database_path,
):
    for _ in range(9):
        create_test_ticket(database_path)

    barrier = Barrier(2)

    def attempt():
        barrier.wait(timeout=5)

        try:
            create_test_ticket(database_path)

        except ResourceLimitError:
            return "rejected"

        return "accepted"

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(attempt)
        second = executor.submit(attempt)

        results = [
            first.result(timeout=15),
            second.result(timeout=15),
        ]

    assert sorted(results) == [
        "accepted",
        "rejected",
    ]

    assert count_tickets(database_path) == 10


def test_tool_reports_quota_violation(database_path):
    fill_quota(database_path)

    user = UserContext(
        user_id=USER_ID,
        role="student",
    )

    result = execute_tool(
        tool_name="create_support_ticket",
        arguments=ARGUMENTS.model_dump(),
        user=user,
        database_path=database_path,
    )

    assert result["success"] is False

    assert result["error_code"] == (
        "RESOURCE_LIMIT_EXCEEDED"
    )

    assert result["retry_after"] > 0

    assert count_tickets(database_path) == 10


def test_administrator_ticket_creation_is_limited(
    database_path,
):
    admin = UserContext(
        user_id="quota_admin_001",
        role="admin",
    )

    for _ in range(10):
        result = execute_tool(
            tool_name="create_support_ticket",
            arguments=ARGUMENTS.model_dump(),
            user=admin,
            database_path=database_path,
        )

        assert result["success"] is True

    rejected = execute_tool(
        tool_name="create_support_ticket",
        arguments=ARGUMENTS.model_dump(),
        user=admin,
        database_path=database_path,
    )

    assert rejected["success"] is False

    assert rejected["error_code"] == (
        "RESOURCE_LIMIT_EXCEEDED"
    )

    assert count_tickets(
        database_path,
        admin.user_id,
    ) == 10
