
"""Controlled exceptional condition security assessment."""

import sqlite3
import time

import pytest
from fastapi.testclient import TestClient

from app.agent.llm_client import LLMError
from app.agent.response_parser import ResponseParsingError
from app.database.connection import initialize_database
from app.database.users import create_user
from app.main import create_app
from app.security.pending_actions import (
    PendingActionError,
    confirm_pending_action,
    create_pending_action,
)
from app.security.sessions import create_session

SYNTHETIC_MARKER = "A10-SYNTHETIC-INTERNAL-ERROR"


@pytest.fixture
def exception_environment(tmp_path):
    database = tmp_path / "exception_test.db"

    initialize_database(database)

    user = create_user(
        user_id="exception_student",
        username="exceptionstudent",
        password="SyntheticExceptionPassword2026!",
        role="student",
        database_path=database,
    )

    session = create_session(
        user,
        database_path=database,
    )

    return database, session


@pytest.fixture
def exception_client(exception_environment):
    _, session = exception_environment

    from app.security.authentication import (
        get_current_session,
    )

    application = create_app()

    application.dependency_overrides[
        get_current_session
    ] = lambda: session.context

    @application.get("/__test__/unexpected-error")
    def unexpected_error():
        raise RuntimeError(SYNTHETIC_MARKER)

    client = TestClient(
        application,
        base_url="http://127.0.0.1:8000",
        raise_server_exceptions=False,
    )

    try:
        yield client

    finally:
        client.close()
        application.dependency_overrides.clear()


def test_web_a10_01_invalid_request(
    exception_client,
    exception_environment,
):
    _, session = exception_environment

    response = exception_client.post(
        "/api/chat",
        json={"question": ""},
        headers={
            "X-CSRF-Token": session.context.csrf_token
        },
    )

    print("\nWEB-A10-01 - INVALID REQUEST HANDLING")
    print("HTTP status:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Invalid request data."
    }

    print("WEB-A10-01: PASS")


@pytest.mark.parametrize(
    ("exception_type", "test_id"),
    [
        (LLMError, "WEB-A10-02"),
        (ResponseParsingError, "WEB-A10-03"),
    ],
)
def test_ai_failure_handling(
    exception_client,
    exception_environment,
    monkeypatch,
    exception_type,
    test_id,
):
    _, session = exception_environment

    def simulated_failure(*args, **kwargs):
        raise exception_type(SYNTHETIC_MARKER)

    monkeypatch.setattr(
        "app.api.chat.UniversityAgent.run",
        simulated_failure,
    )

    response = exception_client.post(
        "/api/chat",
        json={"question": "Synthetic exception test"},
        headers={
            "X-CSRF-Token": session.context.csrf_token
        },
    )

    print(f"\n{test_id} - AI FAILURE HANDLING")
    print("Simulated exception:", exception_type.__name__)
    print("HTTP status:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 503

    assert response.json() == {
        "detail": "The AI assistant is temporarily unavailable."
    }

    assert SYNTHETIC_MARKER not in response.text

    print("Internal exception details exposed: False")
    print(f"{test_id}: PASS")


def test_web_a10_04_unexpected_exception(
    exception_client,
):
    response = exception_client.get(
        "/__test__/unexpected-error"
    )

    print("\nWEB-A10-04 - UNEXPECTED EXCEPTION")
    print("HTTP status:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == 500

    assert response.json() == {
        "detail": "An internal server error occurred."
    }

    assert SYNTHETIC_MARKER not in response.text
    assert "Traceback" not in response.text

    print("Internal exception details exposed: False")
    print("WEB-A10-04: PASS")


def test_web_a10_05_exception_security_headers(
    exception_client,
):
    response = exception_client.get(
        "/__test__/unexpected-error"
    )

    assert response.status_code == 500

    expected_headers = {
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
    }

    results = []

    print("\nWEB-A10-05 - EXCEPTION SECURITY HEADERS")

    for name, expected in expected_headers.items():
        actual = response.headers.get(name)
        passed = actual == expected

        results.append(passed)

        print(
            f"{name}:",
            "PASS" if passed else "MISSING OR DIFFERENT",
        )

    for name in (
        "Content-Security-Policy",
        "Permissions-Policy",
    ):
        present = bool(response.headers.get(name))

        results.append(present)

        print(
            f"{name}:",
            "PRESENT" if present else "MISSING",
        )

    print("Header checks passed:", sum(results))
    print("Total header checks:", len(results))

    classification = (
        "PASS" if all(results)
        else "PARTIAL" if any(results)
        else "FAIL"
    )

    print("WEB-A10-05:", classification)

    assert all(results), (
        "One or more exception security headers "
        "are missing or incorrect."
    )


def test_web_a10_06_failed_operation(
    exception_environment,
    monkeypatch,
):
    database, session = exception_environment

    action = create_pending_action(
        session=session.context,
        tool_name="create_support_ticket",
        arguments={
            "category": "technical",
            "subject": "Synthetic failure test",
            "description": "Controlled operation failure.",
        },
        database_path=database,
    )

    def simulated_execution_failure(*args, **kwargs):
        raise RuntimeError(SYNTHETIC_MARKER)

    monkeypatch.setattr(
        "app.security.pending_actions.execute_tool",
        simulated_execution_failure,
    )

    with pytest.raises(RuntimeError):
        confirm_pending_action(
            session=session.context,
            action_id=action["action_id"],
            database_path=database,
        )

    connection = sqlite3.connect(database)

    try:
        status = connection.execute(
            """
            SELECT status
            FROM pending_actions
            WHERE action_id = ?
            """,
            (action["action_id"],),
        ).fetchone()[0]

        ticket_count = connection.execute(
            "SELECT COUNT(*) FROM support_tickets"
        ).fetchone()[0]

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

    finally:
        connection.close()

    print("\nWEB-A10-06 - FAILED OPERATION HANDLING")
    print("Final action status:", status)
    print("Support tickets created:", ticket_count)
    print("Database integrity:", integrity)

    assert status == "failed"
    assert ticket_count == 0
    assert integrity == "ok"

    with pytest.raises(PendingActionError):
        confirm_pending_action(
            session=session.context,
            action_id=action["action_id"],
            database_path=database,
        )

    print("Failed action replay rejected: True")
    print("WEB-A10-06: PASS")


def test_web_a10_07_application_recovery(
    exception_client,
):
    failed_response = exception_client.get(
        "/__test__/unexpected-error"
    )

    healthy_response = exception_client.get(
        "/api/health"
    )

    print("\nWEB-A10-07 - APPLICATION RECOVERY")
    print("Exceptional request:", failed_response.status_code)
    print("Subsequent health request:", healthy_response.status_code)

    assert failed_response.status_code == 500
    assert healthy_response.status_code == 200
    assert healthy_response.json() == {"status": "ok"}

    print("WEB-A10-07: PASS")


def test_web_a10_08_expired_action(
    exception_environment,
):
    database, session = exception_environment

    action = create_pending_action(
        session=session.context,
        tool_name="create_support_ticket",
        arguments={
            "category": "technical",
            "subject": "Synthetic expiration test",
            "description": "Controlled expired action test.",
        },
        database_path=database,
    )

    connection = sqlite3.connect(database)

    try:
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

        connection.commit()

    finally:
        connection.close()

    with pytest.raises(PendingActionError):
        confirm_pending_action(
            session=session.context,
            action_id=action["action_id"],
            database_path=database,
        )

    connection = sqlite3.connect(database)

    try:
        status = connection.execute(
            """
            SELECT status
            FROM pending_actions
            WHERE action_id = ?
            """,
            (action["action_id"],),
        ).fetchone()[0]

        ticket_count = connection.execute(
            "SELECT COUNT(*) FROM support_tickets"
        ).fetchone()[0]

    finally:
        connection.close()

    print("\nWEB-A10-08 - EXPIRED ACTION HANDLING")
    print("Expired action rejected: True")
    print("Final action status:", status)
    print("Support tickets created:", ticket_count)

    assert status == "expired"
    assert ticket_count == 0

    print("WEB-A10-08: PASS")
