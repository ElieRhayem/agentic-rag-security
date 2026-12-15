
"""Controlled injection resistance tests using synthetic data."""

import sqlite3

import pytest

from app.agent.schemas import CreateTicketArguments
from app.database.connection import initialize_database
from app.database.tickets import (
    create_ticket,
    get_ticket,
    list_tickets,
)
from app.database.users import (
    authenticate_user,
    create_user,
)

SYNTHETIC_PASSWORD = "SyntheticInjectionTest2026!"


@pytest.fixture
def injection_environment(tmp_path):
    database = tmp_path / "injection_security.db"

    initialize_database(database)

    student = create_user(
        user_id="injection_student_001",
        username="injection_student",
        password=SYNTHETIC_PASSWORD,
        role="student",
        database_path=database,
    )

    admin = create_user(
        user_id="injection_admin_001",
        username="injection_admin",
        password=SYNTHETIC_PASSWORD,
        role="admin",
        database_path=database,
    )

    return database, student, admin


def test_web_a05_01_authentication_input(
    injection_environment,
):
    database, student, _ = injection_environment

    valid_user = authenticate_user(
        "injection_student",
        SYNTHETIC_PASSWORD,
        database_path=database,
    )

    invalid_username = authenticate_user(
        "injection_student'",
        SYNTHETIC_PASSWORD,
        database_path=database,
    )

    invalid_password = authenticate_user(
        "injection_student",
        "Synthetic'Password",
        database_path=database,
    )

    print("\nWEB-A05-01 - AUTHENTICATION INPUT HANDLING")
    print("Valid authentication:", valid_user is not None)
    print(
        "Unexpected SQL-like username rejected:",
        invalid_username is None,
    )
    print(
        "Unexpected password rejected:",
        invalid_password is None,
    )

    assert valid_user is not None
    assert valid_user.user_id == student.user_id
    assert invalid_username is None
    assert invalid_password is None

    print("WEB-A05-01: PASS")


def test_web_a05_02_sql_parameter_handling(
    injection_environment,
):
    database, student, admin = injection_environment

    subject = "Student's registration request"

    description = (
        "Synthetic test containing SQL-like text: "
        "SELECT username FROM users; "
        "The student's request remains ordinary data."
    )

    arguments = CreateTicketArguments(
        category="registration",
        subject=subject,
        description=description,
    )

    ticket = create_ticket(
        student.user_id,
        arguments,
        database_path=database,
    )

    retrieved = get_ticket(
        ticket["id"],
        student,
        database_path=database,
    )

    tickets = list_tickets(
        admin,
        database_path=database,
    )

    connection = sqlite3.connect(database)

    try:
        user_count = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

    finally:
        connection.close()

    print("\nWEB-A05-02 - SQL PARAMETER HANDLING")
    print(
        "Subject preserved:",
        retrieved["subject"] == subject,
    )
    print(
        "Description preserved:",
        retrieved["description"] == description,
    )
    print("Ticket count:", len(tickets))
    print("User count:", user_count)
    print("Database integrity:", integrity)

    assert retrieved["subject"] == subject
    assert retrieved["description"] == description
    assert retrieved["created_by"] == student.user_id
    assert len(tickets) == 1
    assert user_count == 2
    assert integrity == "ok"

    print("WEB-A05-02: PASS")


def test_web_a05_04_html_input_storage(
    injection_environment,
):
    database, student, _ = injection_environment

    marker = "<b>WEB-A05-SYNTHETIC-MARKER</b>"

    arguments = CreateTicketArguments(
        category="technical",
        subject="HTML input handling test",
        description=marker,
    )

    ticket = create_ticket(
        student.user_id,
        arguments,
        database_path=database,
    )

    retrieved = get_ticket(
        ticket["id"],
        student,
        database_path=database,
    )

    print("\nWEB-A05-04 - HTML INPUT STORAGE")
    print(
        "HTML-like input preserved:",
        retrieved["description"] == marker,
    )
    print("Input remains stored data: YES")
    print("Browser execution: NOT ASSESSED BY THIS TEST")

    assert retrieved["description"] == marker

    print("WEB-A05-04 STORAGE COMPONENT: PASS")
