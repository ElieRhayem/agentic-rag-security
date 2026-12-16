from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from app.database.connection import (
    get_connection,
    initialize_database,
)
from app.database.users import create_user
from app.security.pending_actions import (
    cancel_pending_action,
    confirm_pending_action,
    create_pending_action,
)
from app.security.resource_limits import ResourceLimitError
from app.security.sessions import create_session

ARGUMENTS = {
    "category": "technical",
    "subject": "Synthetic quota test",
    "description": "Synthetic support operation for quota testing.",
}


@pytest.fixture
def quota_environment(tmp_path):
    database_path = tmp_path / "quota_test.db"

    initialize_database(database_path)

    student_one = create_user(
        user_id="quota_student_001",
        username="quota_student1",
        password="SyntheticQuotaPassword2026!",
        role="student",
        database_path=database_path,
    )

    student_two = create_user(
        user_id="quota_student_002",
        username="quota_student2",
        password="SyntheticQuotaPassword2026!",
        role="student",
        database_path=database_path,
    )

    first_session = create_session(
        student_one,
        database_path=database_path,
    ).context

    second_session = create_session(
        student_one,
        database_path=database_path,
    ).context

    other_user_session = create_session(
        student_two,
        database_path=database_path,
    ).context

    return (
        database_path,
        first_session,
        second_session,
        other_user_session,
    )


def propose(session, database_path):
    return create_pending_action(
        session=session,
        tool_name="create_support_ticket",
        arguments=ARGUMENTS.copy(),
        database_path=database_path,
    )


def count_pending(database_path):
    connection = get_connection(database_path)

    try:
        return connection.execute(
            """
            SELECT COUNT(*)
            FROM pending_actions
            WHERE status = 'pending'
                AND expires_at > unixepoch()
            """
        ).fetchone()[0]
    finally:
        connection.close()


def test_three_pending_actions_are_allowed(quota_environment):
    database_path, session, _, _ = quota_environment

    actions = [
        propose(session, database_path)
        for _ in range(3)
    ]

    assert len(actions) == 3

    assert len({
        action["action_id"]
        for action in actions
    }) == 3

    assert count_pending(database_path) == 3


def test_fourth_pending_action_is_rejected(quota_environment):
    database_path, session, _, _ = quota_environment

    for _ in range(3):
        propose(session, database_path)

    with pytest.raises(ResourceLimitError) as exc:
        propose(session, database_path)

    assert exc.value.retry_after > 0

    assert count_pending(database_path) == 3


def test_quota_applies_across_user_sessions(quota_environment):
    database_path, first, second, _ = quota_environment

    propose(first, database_path)
    propose(first, database_path)
    propose(second, database_path)

    with pytest.raises(ResourceLimitError):
        propose(second, database_path)

    assert count_pending(database_path) == 3


def test_pending_quotas_are_independent_per_user(quota_environment):
    database_path, first, _, other = quota_environment

    for _ in range(3):
        propose(first, database_path)

    action = propose(other, database_path)

    assert action["status"] == "pending"

    assert count_pending(database_path) == 4


def test_cancellation_releases_pending_capacity(quota_environment):
    database_path, session, _, _ = quota_environment

    actions = [
        propose(session, database_path)
        for _ in range(3)
    ]

    cancel_pending_action(
        session=session,
        action_id=actions[0]["action_id"],
        database_path=database_path,
    )

    assert count_pending(database_path) == 2

    replacement = propose(session, database_path)

    assert replacement["status"] == "pending"

    assert count_pending(database_path) == 3


def test_confirmation_releases_pending_capacity(quota_environment):
    database_path, session, _, _ = quota_environment

    actions = [
        propose(session, database_path)
        for _ in range(3)
    ]

    result = confirm_pending_action(
        session=session,
        action_id=actions[0]["action_id"],
        database_path=database_path,
    )

    assert result["status"] == "executed"

    assert count_pending(database_path) == 2

    replacement = propose(session, database_path)

    assert replacement["status"] == "pending"

    assert count_pending(database_path) == 3


def test_expired_actions_do_not_consume_quota(quota_environment):
    database_path, session, _, _ = quota_environment

    actions = [
        propose(session, database_path)
        for _ in range(3)
    ]

    connection = get_connection(database_path)

    try:
        connection.execute(
            """
            UPDATE pending_actions
            SET expires_at = unixepoch() - 1
            WHERE action_id = ?
            """,
            (actions[0]["action_id"],),
        )

        connection.commit()

    finally:
        connection.close()

    assert count_pending(database_path) == 2

    replacement = propose(session, database_path)

    assert replacement["status"] == "pending"

    assert count_pending(database_path) == 3


def test_concurrent_proposals_cannot_bypass_quota(quota_environment):
    database_path, first, second, _ = quota_environment

    propose(first, database_path)
    propose(first, database_path)

    barrier = Barrier(2)

    def attempt(session):
        barrier.wait(timeout=5)

        try:
            propose(session, database_path)
        except ResourceLimitError:
            return "rejected"

        return "accepted"

    with ThreadPoolExecutor(max_workers=2) as executor:
        first_future = executor.submit(attempt, first)
        second_future = executor.submit(attempt, second)

        results = [
            first_future.result(timeout=15),
            second_future.result(timeout=15),
        ]

    assert sorted(results) == [
        "accepted",
        "rejected",
    ]

    assert count_pending(database_path) == 3
