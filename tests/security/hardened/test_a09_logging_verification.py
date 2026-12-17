
import logging
import sqlite3

import pytest

from app.agent.schemas import CreateTicketArguments
from app.database.connection import initialize_database
from app.database.users import authenticate_user, create_user
from app.security.pending_actions import (
    confirm_pending_action,
    create_pending_action,
)
from app.security.sessions import create_session, delete_session

PASSWORD = "SyntheticA09Password2026!"
INVALID_PASSWORD = "SyntheticInvalidA09Password2026!"


@pytest.fixture
def audit_environment(tmp_path):
    database = tmp_path / "a09_verified.db"

    initialize_database(database)

    user = create_user(
        user_id="a09_student",
        username="a09student",
        password=PASSWORD,
        role="student",
        database_path=database,
    )

    return database, user


def read_audit_events(database):
    with sqlite3.connect(database) as connection:
        return connection.execute(
            """
            SELECT event_type, outcome
            FROM security_audit_events
            """
        ).fetchall()


def test_failed_authentication_is_audited(audit_environment):
    database, _ = audit_environment

    result = authenticate_user(
        "a09student",
        INVALID_PASSWORD,
        database_path=database,
    )

    assert result is None

    events = read_audit_events(database)

    assert ("authentication.login", "failure") in events

    print("A09_FAILED_AUTHENTICATION_AUDIT: PASS")


def test_session_lifecycle_is_audited(audit_environment):
    database, user = audit_environment

    session = create_session(
        user,
        database_path=database,
    )

    assert delete_session(
        session.token,
        database_path=database,
    )

    events = read_audit_events(database)

    assert ("session.created", "success") in events
    assert ("session.deleted", "success") in events

    print("A09_SESSION_LIFECYCLE_AUDIT: PASS")


def test_authorization_denial_is_audited(audit_environment):
    database, user = audit_environment

    session = create_session(
        user,
        database_path=database,
    )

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

    events = read_audit_events(database)

    assert ("authorization.denied", "denied") in events

    print("A09_AUTHORIZATION_DENIAL_AUDIT: PASS")


def test_operation_lifecycle_is_audited(audit_environment):
    database, user = audit_environment

    session = create_session(
        user,
        database_path=database,
    )

    arguments = CreateTicketArguments(
        category="technical",
        subject="Synthetic A09 audit test",
        description="Controlled security audit verification.",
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

    events = read_audit_events(database)

    assert ("action.proposed", "success") in events
    assert ("action.confirmed", "success") in events

    print("A09_OPERATION_LIFECYCLE_AUDIT: PASS")


def test_sensitive_credentials_are_not_logged(
    audit_environment,
    caplog,
):
    database, user = audit_environment

    caplog.clear()

    with caplog.at_level(logging.DEBUG):
        authenticate_user(
            "a09student",
            INVALID_PASSWORD,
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

    captured = caplog.text

    sensitive_values = [
        PASSWORD,
        INVALID_PASSWORD,
        session.token,
        session.context.csrf_token,
    ]

    for value in sensitive_values:
        assert value not in captured

    print("A09_SENSITIVE_INFORMATION_PROTECTION: PASS")
