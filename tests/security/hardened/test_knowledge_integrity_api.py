import sqlite3
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.agent.orchestrator import AgentResponse
from app.agent.schemas import UserContext
from app.config import get_settings
from app.database.connection import initialize_database
from app.database.users import create_user
from app.main import create_app
from app.security.alerts import record_security_alert
from app.security.knowledge_integrity import KnowledgeIntegrityError
from app.security.sessions import create_session

BASE_URL = "http://127.0.0.1:8000"

INTERNAL_MARKER = "SYNTHETIC-INTERNAL-INTEGRITY-DETAIL"

EXPECTED_ERROR = (
    "The knowledge service is temporarily unavailable."
)


@pytest.fixture
def integrity_environment(tmp_path, monkeypatch):

    import app.main as main_module
    from app.api import chat as chat_api
    from app.security import authentication, sessions

    database_path = tmp_path / "integrity_api_test.db"

    monkeypatch.setattr(
        chat_api,
        "record_security_alert",
        lambda **event: record_security_alert(
            **event,
            database_path=database_path,
        ),
    )

    initialize_database(database_path)

    user = create_user(
        user_id="integrity_student_001",
        username="integrity_student",
        password="SyntheticIntegrityPassword2026!",
        role="student",
        database_path=database_path,
    )

    assert isinstance(user, UserContext)

    created = create_session(
        user,
        database_path=database_path,
    )

    monkeypatch.setattr(
        main_module,
        "initialize_database",
        lambda: None,
    )

    monkeypatch.setattr(
        main_module,
        "cleanup_expired_sessions",
        lambda: None,
    )

    monkeypatch.setattr(
        authentication,
        "get_session",
        lambda token: sessions.get_session(
            token,
            database_path=database_path,
        ),
    )

    agent = Mock()

    agent.run.return_value = AgentResponse(
        answer="Synthetic trusted policy answer."
    )

    monkeypatch.setattr(
        chat_api,
        "UniversityAgent",
        Mock(return_value=agent),
    )

    pending_action = Mock()

    monkeypatch.setattr(
        chat_api,
        "create_pending_action",
        pending_action,
    )

    application = create_app()

    with TestClient(
        application,
        base_url=BASE_URL,
    ) as client:

        client.cookies.set(
            get_settings().session_cookie_name,
            created.token,
        )

        yield {
            "client": client,
            "agent": agent,
            "pending_action": pending_action,
            "headers": {
                "X-CSRF-Token": (
                    created.context.csrf_token
                ),
            },
            "database_path": database_path,
        }


def send_chat(environment):

    return environment["client"].post(
        "/api/chat",
        json={
            "question": "What is the attendance policy?"
        },
        headers=environment["headers"],
    )


def configure_integrity_failure(environment):

    environment["agent"].run.side_effect = (
        KnowledgeIntegrityError(INTERNAL_MARKER)
    )


def test_trusted_chat_remains_available(
    integrity_environment,
):

    response = send_chat(integrity_environment)

    assert response.status_code == 200

    assert response.json()["answer"] == (
        "Synthetic trusted policy answer."
    )


def test_integrity_violation_returns_503(
    integrity_environment,
):

    configure_integrity_failure(
        integrity_environment
    )

    response = send_chat(integrity_environment)

    assert response.status_code == 503

    assert response.json() == {
        "detail": EXPECTED_ERROR,
    }


def test_integrity_error_does_not_disclose_details(
    integrity_environment,
):

    configure_integrity_failure(
        integrity_environment
    )

    response = send_chat(integrity_environment)

    assert response.status_code == 503

    assert INTERNAL_MARKER not in response.text

    assert "KnowledgeIntegrityError" not in response.text

    assert "Traceback" not in response.text


def test_integrity_error_prevents_pending_action(
    integrity_environment,
):

    configure_integrity_failure(
        integrity_environment
    )

    response = send_chat(integrity_environment)

    assert response.status_code == 503

    integrity_environment[
        "pending_action"
    ].assert_not_called()


def test_integrity_failure_releases_concurrency_slot(
    integrity_environment,
):

    configure_integrity_failure(
        integrity_environment
    )

    failed = send_chat(integrity_environment)

    assert failed.status_code == 503

    integrity_environment[
        "agent"
    ].run.side_effect = None

    recovered = send_chat(integrity_environment)

    assert recovered.status_code == 200


def test_integrity_error_preserves_security_headers(
    integrity_environment,
):

    configure_integrity_failure(
        integrity_environment
    )

    response = send_chat(integrity_environment)

    assert response.status_code == 503

    assert response.headers["Cache-Control"] == "no-store"

    assert response.headers[
        "X-Content-Type-Options"
    ] == "nosniff"

    assert response.headers[
        "X-Frame-Options"
    ] == "DENY"

    assert "Content-Security-Policy" in response.headers

    assert response.headers[
        "Referrer-Policy"
    ] == "no-referrer"

    assert "Permissions-Policy" in response.headers

def test_integrity_failure_creates_persistent_security_alert(
    integrity_environment,
):

    configure_integrity_failure(integrity_environment)

    response = send_chat(integrity_environment)

    assert response.status_code == 503

    database_path = integrity_environment["database_path"]

    with sqlite3.connect(database_path) as connection:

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
            "knowledge.integrity_failure",
            "critical",
            "knowledge.integrity_verification",
            "integrity_student_001",
            "knowledge_base",
            "chat",
            "open",
        )
    ]

    print("[PASS] Integrity violation detected")
    print("[PASS] HTTP 503 preserved")
    print("[PASS] Critical alert persisted")
    print("[PASS] Alert metadata verified")

    print("KNOWLEDGE_INTEGRITY_ALERT_TEST_PASSED")