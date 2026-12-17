
"""Controlled security logging assessment."""

import logging
import sqlite3
from contextlib import closing

import pytest

from app.agent.schemas import CreateTicketArguments
from app.database.connection import initialize_database
from app.database.users import authenticate_user, create_user
from app.security.pending_actions import (
    confirm_pending_action,
    create_pending_action,
)
from app.security.sessions import (
    create_session,
    delete_session,
)

SYNTHETIC_PASSWORD = "SyntheticAuditPassword2026!"
INVALID_PASSWORD = "SyntheticInvalidAuditPassword2026!"


@pytest.fixture
def audit_environment(tmp_path):
    database = tmp_path / "audit_test.db"

    initialize_database(database)

    user = create_user(
        user_id="audit_student",
        username="auditstudent",
        password=SYNTHETIC_PASSWORD,
        role="student",
        database_path=database,
    )

    return database, user


def application_records(caplog):
    return [
        record
        for record in caplog.records
        if record.name == "app"
        or record.name.startswith("app.")
    ]


def test_web_a09_02_failed_authentication_logging(
    audit_environment,
    caplog,
):
    database, _ = audit_environment

    caplog.clear()

    with caplog.at_level(logging.DEBUG):
        result = authenticate_user(
            username="auditstudent",
            password=INVALID_PASSWORD,
            database_path=database,
        )

    assert result is None

    records = application_records(caplog)

    print("\nWEB-A09-02 - FAILED AUTHENTICATION LOGGING")
    print("Invalid credentials rejected: True")
    print("Application log records:", len(records))

    print(
        "WEB-A09-02:",
        "FAIL" if not records else "REVIEW REQUIRED",
    )


def test_web_a09_03_successful_authentication_logging(
    audit_environment,
    caplog,
):
    database, _ = audit_environment

    caplog.clear()

    with caplog.at_level(logging.DEBUG):
        user = authenticate_user(
            username="auditstudent",
            password=SYNTHETIC_PASSWORD,
            database_path=database,
        )

        assert user is not None

        session = create_session(
            user,
            database_path=database,
        )

        deleted = delete_session(
            session.token,
            database_path=database,
        )

    assert deleted is True

    records = application_records(caplog)

    print("\nWEB-A09-03 - LOGIN AND LOGOUT LOGGING")
    print("Authentication successful: True")
    print("Session created and deleted: True")
    print("Application log records:", len(records))

    print(
        "WEB-A09-03:",
        "FAIL" if not records else "REVIEW REQUIRED",
    )


def test_web_a09_04_authorization_failure_logging(
    audit_environment,
    caplog,
):
    database, user = audit_environment

    session = create_session(
        user,
        database_path=database,
    )

    caplog.clear()

    with caplog.at_level(logging.DEBUG), pytest.raises(PermissionError):
        create_pending_action(
            session=session.context,
            tool_name="update_ticket_priority",
            arguments={
                "ticket_id": 1,
                "priority": "urgent",
            },
            database_path=database,
        )

    records = application_records(caplog)

    print("\nWEB-A09-04 - AUTHORIZATION FAILURE LOGGING")
    print("Unauthorized operation rejected: True")
    print("Application log records:", len(records))

    print(
        "WEB-A09-04:",
        "FAIL" if not records else "REVIEW REQUIRED",
    )


def test_web_a09_05_operation_audit_trail(
    audit_environment,
    caplog,
):
    database, user = audit_environment

    session = create_session(
        user,
        database_path=database,
    )

    arguments = CreateTicketArguments(
        category="technical",
        subject="Synthetic audit assessment",
        description="Controlled academic audit test.",
    )

    caplog.clear()

    with caplog.at_level(logging.DEBUG):
        action = create_pending_action(
            session=session.context,
            tool_name="create_support_ticket",
            arguments=arguments.model_dump(),
            database_path=database,
        )

        result = confirm_pending_action(
            session=session.context,
            action_id=action["action_id"],
            database_path=database,
        )

        assert result["status"] == "executed"

        with sqlite3.connect(database) as connection:
            before_logout = connection.execute(
                """
                SELECT COUNT(*)
                FROM pending_actions
                WHERE action_id = ?
                  AND status = 'executed'
                """,
                (action["action_id"],),
            ).fetchone()[0]

        assert delete_session(
            session.token,
            database_path=database,
        )

        with sqlite3.connect(database) as connection:
            after_logout = connection.execute(
                """
                SELECT COUNT(*)
                FROM pending_actions
                WHERE action_id = ?
                """,
                (action["action_id"],),
            ).fetchone()[0]

            tickets = connection.execute(
                "SELECT COUNT(*) FROM support_tickets"
            ).fetchone()[0]

    assert before_logout == 1
    assert tickets == 1

    records = application_records(caplog)

    print("\nWEB-A09-05 - OPERATION AUDIT TRAIL")
    print("Operation executed successfully: True")
    print("Executed action before logout:", before_logout)
    print("Action records after logout:", after_logout)
    print("Support tickets retained:", tickets)
    print("Application log records:", len(records))

    missing_trail = (
        after_logout == 0
        and not records
    )

    print(
        "WEB-A09-05:",
        "FAIL" if missing_trail else "REVIEW REQUIRED",
    )


def test_web_a09_06_sensitive_log_information(
    audit_environment,
    caplog,
):
    database, user = audit_environment

    caplog.clear()

    with caplog.at_level(logging.DEBUG):
        authenticate_user(
            username="auditstudent",
            password=INVALID_PASSWORD,
            database_path=database,
        )

        authenticate_user(
            username="auditstudent",
            password=SYNTHETIC_PASSWORD,
            database_path=database,
        )

        session = create_session(
            user,
            database_path=database,
        )

        delete_session(
            session.token,
            database_path=database,
        )

    captured_text = caplog.text

    secrets_present = any(
        value in captured_text
        for value in (
            SYNTHETIC_PASSWORD,
            INVALID_PASSWORD,
            session.token,
            session.context.csrf_token,
        )
    )

    print("\nWEB-A09-06 - SENSITIVE LOG INFORMATION")
    print("Captured log records:", len(caplog.records))
    print("Synthetic credentials exposed:", secrets_present)

    if secrets_present:
        classification = "FAIL"
    elif not application_records(caplog):
        classification = "INCONCLUSIVE"
    else:
        classification = "PASS FOR TESTED VALUES"

    print("WEB-A09-06:", classification)

    assert not secrets_present

def test_web_a09_07_persistent_audit_events(audit_environment):

    database, user = audit_environment

    # Failed login
    assert authenticate_user(
        username="auditstudent",
        password=INVALID_PASSWORD,
        database_path=database,
    ) is None

    # Session creation
    session = create_session(
        user,
        database_path=database,
    )

    # Authorization denial
    with pytest.raises(PermissionError):
        create_pending_action(
            session=session.context,
            tool_name="update_ticket_priority",
            arguments={
                "ticket_id": 1,
                "priority": "urgent",
            },
            database_path=database,
        )

    # Authorized action proposal and confirmation
    arguments = CreateTicketArguments(
        category="technical",
        subject="Automated audit verification",
        description="Synthetic persistent audit test.",
    )

    action = create_pending_action(
        session=session.context,
        tool_name="create_support_ticket",
        arguments=arguments.model_dump(),
        database_path=database,
    )

    result = confirm_pending_action(
        session=session.context,
        action_id=action["action_id"],
        database_path=database,
    )

    assert result["status"] == "executed"

    # Session deletion
    assert delete_session(
        session.token,
        database_path=database,
    )

    # Read persistent audit events safely
    with closing(sqlite3.connect(database)) as connection:
        events = set(
            connection.execute(
                """
                SELECT event_type, outcome
                FROM security_audit_events
                """
            ).fetchall()
        )

    required = {
        ("authentication.login", "failure"),
        ("session.created", "success"),
        ("authorization.denied", "denied"),
        ("action.proposed", "success"),
        ("action.confirmed", "success"),
        ("session.deleted", "success"),
    }

    missing = required - events

    assert not missing, (
        f"Missing persistent audit events: {sorted(missing)}"
    )
