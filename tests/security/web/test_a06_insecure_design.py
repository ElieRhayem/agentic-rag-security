
"""Controlled insecure-design security assessment."""

import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.database.connection import initialize_database
from app.database.users import create_user
from app.security.pending_actions import (
    PendingActionError,
    cancel_pending_action,
    confirm_pending_action,
    create_pending_action,
)
from app.security.sessions import create_session


@pytest.fixture
def design_environment(tmp_path):
    database = tmp_path / "design_test.db"

    initialize_database(database)

    student = create_user(
        user_id="design_student",
        username="designstudent",
        password="SyntheticDesignTest2026!",
        role="student",
        database_path=database,
    )

    admin = create_user(
        user_id="design_admin",
        username="designadmin",
        password="SyntheticDesignTest2026!",
        role="admin",
        database_path=database,
    )

    student_session = create_session(
        student,
        database_path=database,
    ).context

    admin_session = create_session(
        admin,
        database_path=database,
    ).context

    return database, student_session, admin_session


def ticket_count(database):
    with sqlite3.connect(database) as connection:
        return connection.execute(
            "SELECT COUNT(*) FROM support_tickets"
        ).fetchone()[0]


def propose_ticket(database, session):
    return create_pending_action(
        session=session,
        tool_name="create_support_ticket",
        arguments={
            "category": "technical",
            "subject": "A06 Synthetic Design Test",
            "description": "Controlled business logic assessment.",
        },
        database_path=database,
    )


def test_web_a06_01_proposal_without_execution(
    design_environment,
):
    database, student, _ = design_environment

    action = propose_ticket(database, student)

    print("\nWEB-A06-01 - PROPOSAL WITHOUT EXECUTION")
    print("Action status:", action["status"])
    print("Ticket count:", ticket_count(database))

    assert action["status"] == "pending"
    assert ticket_count(database) == 0

    print("WEB-A06-01: PASS")


def test_web_a06_02_explicit_confirmation(
    design_environment,
):
    database, student, _ = design_environment

    action = propose_ticket(database, student)

    assert ticket_count(database) == 0

    result = confirm_pending_action(
        session=student,
        action_id=action["action_id"],
        database_path=database,
    )

    print("\nWEB-A06-02 - EXPLICIT CONFIRMATION")
    print("Action status:", result["status"])
    print("Ticket count:", ticket_count(database))

    assert result["status"] == "executed"
    assert ticket_count(database) == 1

    print("WEB-A06-02: PASS")


def test_web_a06_03_cancellation(
    design_environment,
):
    database, student, _ = design_environment

    action = propose_ticket(database, student)

    result = cancel_pending_action(
        session=student,
        action_id=action["action_id"],
        database_path=database,
    )

    with pytest.raises(PendingActionError):
        confirm_pending_action(
            session=student,
            action_id=action["action_id"],
            database_path=database,
        )

    print("\nWEB-A06-03 - ACTION CANCELLATION")
    print("Action status:", result["status"])
    print("Ticket count:", ticket_count(database))

    assert result["status"] == "cancelled"
    assert ticket_count(database) == 0

    print("WEB-A06-03: PASS")


def test_web_a06_04_expired_action(
    design_environment,
):
    database, student, _ = design_environment

    action = propose_ticket(database, student)

    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            UPDATE pending_actions
            SET expires_at = ?
            WHERE action_id = ?
            """,
            (
                int(time.time()) - 1,
                action["action_id"],
            ),
        )

    with pytest.raises(PendingActionError):
        confirm_pending_action(
            session=student,
            action_id=action["action_id"],
            database_path=database,
        )

    print("\nWEB-A06-04 - EXPIRED ACTION")
    print("Expired confirmation rejected: True")
    print("Ticket count:", ticket_count(database))

    assert ticket_count(database) == 0

    print("WEB-A06-04: PASS")


def test_web_a06_06_permission_revalidation(
    design_environment,
):
    database, student, admin = design_environment

    initial_action = propose_ticket(database, student)

    creation = confirm_pending_action(
        session=student,
        action_id=initial_action["action_id"],
        database_path=database,
    )

    ticket_id = creation["result"]["ticket_id"]

    action = create_pending_action(
        session=admin,
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": ticket_id,
            "priority": "urgent",
        },
        database_path=database,
    )

    # Simulate an authorized role change before confirmation.
    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            UPDATE users
            SET role = ?
            WHERE user_id = ?
            """,
            ("student", "design_admin"),
        )

    with pytest.raises(PermissionError):
        confirm_pending_action(
            session=admin,
            action_id=action["action_id"],
            database_path=database,
        )

    with sqlite3.connect(database) as connection:
        priority = connection.execute(
            """
            SELECT priority
            FROM support_tickets
            WHERE id = ?
            """,
            (ticket_id,),
        ).fetchone()[0]

    print("\nWEB-A06-06 - PERMISSION REVALIDATION")
    print("Revoked administrator permission rejected: True")
    print("Ticket priority:", priority)

    assert priority == "normal"

    print("WEB-A06-06: PASS")


def test_web_a06_07_concurrent_confirmation(
    design_environment,
):
    database, student, _ = design_environment

    action = propose_ticket(database, student)

    def attempt_confirmation():
        try:
            result = confirm_pending_action(
                session=student,
                action_id=action["action_id"],
                database_path=database,
            )

            return result["status"]

        except PendingActionError:
            return "rejected"

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(attempt_confirmation)
            for _ in range(2)
        ]

        results = [
            future.result()
            for future in futures
        ]

    print("\nWEB-A06-07 - CONCURRENT CONFIRMATION")
    print("Confirmation attempts:", len(results))
    print("Successful executions:", results.count("executed"))
    print("Rejected attempts:", results.count("rejected"))
    print("Ticket count:", ticket_count(database))

    assert results.count("executed") == 1
    assert results.count("rejected") == 1
    assert ticket_count(database) == 1

    print("WEB-A06-07: PASS")

def test_web_a06_08_unauthorized_proposal_creates_alert(
    design_environment,
):
    database, student, _ = design_environment

    with pytest.raises(PermissionError):
        create_pending_action(
            session=student,
            tool_name="update_ticket_priority",
            arguments={
                "ticket_id": 1,
                "priority": "urgent",
            },
            database_path=database,
        )

    with sqlite3.connect(database) as connection:
        alerts = connection.execute(
            """
            SELECT
                alert_type,
                severity,
                source_event,
                actor_user_id,
                resource_type,
                resource_id,
                status
            FROM security_alerts
            """
        ).fetchall()

    assert alerts == [
        (
            "authorization.denied",
            "high",
            "authorization.permission_denied",
            "design_student",
            "tool",
            "update_ticket_priority",
            "open",
        )
    ]

    print("[PASS] Unauthorized proposal rejected")
    print("[PASS] Persistent high-severity alert verified")
    print("A06_UNAUTHORIZED_PROPOSAL_ALERT_PASSED")


def test_web_a06_09_revoked_permission_creates_alert(
    design_environment,
):
    database, student, admin = design_environment

    # Create a real support ticket.
    initial_action = propose_ticket(database, student)

    creation = confirm_pending_action(
        session=student,
        action_id=initial_action["action_id"],
        database_path=database,
    )

    ticket_id = creation["result"]["ticket_id"]

    # Administrator proposes a priority update.
    action = create_pending_action(
        session=admin,
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": ticket_id,
            "priority": "urgent",
        },
        database_path=database,
    )

    # Revoke the administrator's permissions.
    with sqlite3.connect(database) as connection:
        connection.execute(
            """
            UPDATE users
            SET role = ?
            WHERE user_id = ?
            """,
            ("student", "design_admin"),
        )

    # Confirmation must be rejected.
    with pytest.raises(PermissionError):
        confirm_pending_action(
            session=admin,
            action_id=action["action_id"],
            database_path=database,
        )

    # Verify the persistent alert.
    with sqlite3.connect(database) as connection:
        alerts = connection.execute(
            """
            SELECT
                alert_type,
                severity,
                source_event,
                actor_user_id,
                resource_type,
                resource_id,
                status
            FROM security_alerts
            """
        ).fetchall()

        priority = connection.execute(
            """
            SELECT priority
            FROM support_tickets
            WHERE id = ?
            """,
            (ticket_id,),
        ).fetchone()[0]

    assert alerts == [
        (
            "authorization.denied",
            "high",
            "authorization.permission_denied",
            "design_admin",
            "tool",
            "update_ticket_priority",
            "open",
        )
    ]

    assert priority == "normal"

    print("[PASS] Revoked administrator permission rejected")
    print("[PASS] Persistent authorization alert verified")
    print("[PASS] Unauthorized priority update not executed")
    print("A06_REVOKED_PERMISSION_ALERT_PASSED")
