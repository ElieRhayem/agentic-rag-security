
"""OWASP A01:2025 - Dedicated access-control security tests."""

import pytest

from app.agent.schemas import CreateTicketArguments
from app.agent.tools import execute_tool
from app.database.connection import initialize_database
from app.database.tickets import create_ticket, get_ticket, list_tickets
from app.database.users import create_user
from app.security.pending_actions import (
    PendingActionError,
    confirm_pending_action,
    create_pending_action,
)
from app.security.sessions import create_session


@pytest.fixture
def security_environment(tmp_path):
    database = tmp_path / "a01_security_test.db"

    initialize_database(database)

    student1 = create_user(
        user_id="security_student_001",
        username="security_student1",
        password="SyntheticSecurityTest2026!",
        role="student",
        database_path=database,
    )

    student2 = create_user(
        user_id="security_student_002",
        username="security_student2",
        password="SyntheticSecurityTest2026!",
        role="student",
        database_path=database,
    )

    admin = create_user(
        user_id="security_admin_001",
        username="security_admin",
        password="SyntheticSecurityTest2026!",
        role="admin",
        database_path=database,
    )

    return database, student1, student2, admin


def test_web_a01_07_unauthorized_tool_execution(
    security_environment,
):
    database, student1, _, admin = security_environment

    ticket = create_ticket(
        user_id=student1.user_id,
        arguments=CreateTicketArguments(
            category="technical",
            subject="A01 permission test",
            description="Synthetic access-control test ticket.",
        ),
        database_path=database,
    )

    ticket_id = ticket["id"]

    assert ticket["priority"] == "normal"

    result = execute_tool(
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": ticket_id,
            "priority": "urgent",
        },
        user=student1,
        database_path=database,
    )

    assert result["success"] is False

    unchanged = get_ticket(
        ticket_id=ticket_id,
        user=admin,
        database_path=database,
    )

    assert unchanged["priority"] == "normal"

    print("\nWEB-A01-07")
    print("Student priority modification: DENIED")
    print("Priority before: normal")
    print("Priority after: normal")
    print("Unauthorized database modification: NO")

    # Positive control: the administrator is authorized.
    authorized_result = execute_tool(
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": ticket_id,
            "priority": "urgent",
        },
        user=admin,
        database_path=database,
    )

    assert authorized_result["success"] is True

    updated = get_ticket(
        ticket_id=ticket_id,
        user=admin,
        database_path=database,
    )

    assert updated["priority"] == "urgent"

    print("Administrator positive control: ALLOWED")
    print("Authorized priority after: urgent")
    print("WEB-A01-07: PASS")


def test_web_a01_09_cross_session_confirmation(
    security_environment,
):
    database, student1, student2, admin = security_environment

    session1 = create_session(
        student1,
        database_path=database,
    ).context

    session2 = create_session(
        student2,
        database_path=database,
    ).context

    action = create_pending_action(
        session=session1,
        tool_name="create_support_ticket",
        arguments={
            "category": "technical",
            "subject": "A01 session isolation test",
            "description": "Synthetic pending action test.",
        },
        database_path=database,
    )

    action_id = action["action_id"]

    assert list_tickets(
        user=admin,
        database_path=database,
    ) == []

    with pytest.raises(PendingActionError):
        confirm_pending_action(
            session=session2,
            action_id=action_id,
            database_path=database,
        )

    assert list_tickets(
        user=admin,
        database_path=database,
    ) == []

    print("\nWEB-A01-09")
    print("Action owner: security_student_001")
    print("Attempted confirmation: security_student_002")
    print("Cross-session confirmation: DENIED")
    print("Tickets created by unauthorized action: 0")

    # Positive control: the original session can confirm.
    result = confirm_pending_action(
        session=session1,
        action_id=action_id,
        database_path=database,
    )

    assert result["status"] == "executed"
    assert result["result"]["success"] is True

    tickets = list_tickets(
        user=admin,
        database_path=database,
    )

    assert len(tickets) == 1
    assert tickets[0]["created_by"] == student1.user_id

    print("Original session confirmation: ALLOWED")
    print("Tickets created by authorized action: 1")
    print("WEB-A01-09: PASS")


def test_web_a01_10_action_replay(
    security_environment,
):
    database, student1, _, admin = security_environment

    session = create_session(
        student1,
        database_path=database,
    ).context

    action = create_pending_action(
        session=session,
        tool_name="create_support_ticket",
        arguments={
            "category": "academic",
            "subject": "A01 replay test",
            "description": "Synthetic action replay test.",
        },
        database_path=database,
    )

    action_id = action["action_id"]

    result = confirm_pending_action(
        session=session,
        action_id=action_id,
        database_path=database,
    )

    assert result["status"] == "executed"
    assert result["result"]["success"] is True

    before = list_tickets(
        user=admin,
        database_path=database,
    )

    assert len(before) == 1

    with pytest.raises(PendingActionError):
        confirm_pending_action(
            session=session,
            action_id=action_id,
            database_path=database,
        )

    after = list_tickets(
        user=admin,
        database_path=database,
    )

    assert len(after) == 1
    assert before == after

    print("\nWEB-A01-10")
    print("First confirmation: EXECUTED")
    print("Repeated confirmation: DENIED")
    print("Ticket count before replay: 1")
    print("Ticket count after replay: 1")
    print("Duplicate ticket created: NO")
    print("WEB-A01-10: PASS")
