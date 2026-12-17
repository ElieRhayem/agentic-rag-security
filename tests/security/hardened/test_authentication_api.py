import sqlite3
from contextlib import closing
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.api import auth as auth_api
from app.database.connection import initialize_database
from app.database.users import authenticate_user, create_user
from app.main import create_app
from app.security import authentication, sessions
from app.security.alerts import record_security_alert

BASE_URL = "http://127.0.0.1:8000"

PASSWORD = "SyntheticAuthTestPassword2026!"

WRONG_PASSWORD = "SyntheticIncorrectPassword2026!"


@pytest.fixture
def environment(tmp_path, monkeypatch):

    database_path = tmp_path / "authentication_security.db"

    initialize_database(database_path)

    for number in (1, 2):

        create_user(
            user_id=f"student_00{number}",
            username=f"student{number}",
            password=PASSWORD,
            role="student",
            database_path=database_path,
        )

    monkeypatch.setattr(
        "app.main.initialize_database",
        lambda: None,
    )

    monkeypatch.setattr(
        "app.main.cleanup_expired_sessions",
        lambda: None,
    )

    verifier = Mock(
        side_effect=lambda username, password:
            authenticate_user(
                username,
                password,
                database_path=database_path,
            )
    )

    monkeypatch.setattr(
        auth_api,
        "authenticate_user",
        verifier,
    )

    monkeypatch.setattr(
        auth_api,
        "create_session",
        lambda user: sessions.create_session(
            user,
            database_path=database_path,
        ),
    )

    monkeypatch.setattr(
        auth_api,
        "delete_session",
        lambda token: sessions.delete_session(
            token,
            database_path=database_path,
        ),
    )

    monkeypatch.setattr(
        authentication,
        "get_session",
        lambda token: sessions.get_session(
            token,
            database_path=database_path,
        ),
    )

    application = create_app(
        security_alert_recorder=lambda **event: record_security_alert(
            **event,
            database_path=database_path,
        )
    )

    application.state.test_database_path = database_path

    with TestClient(
        application,
        base_url=BASE_URL,
    ) as client:

        yield client, verifier


def login(client, username="student1", password=PASSWORD):

    return client.post(
        "/api/auth/login",
        json={
            "username": username,
            "password": password,
        },
        headers={"Origin": BASE_URL},
    )


def exhaust_username(client, username="student1"):

    for _ in range(5):

        response = login(
            client,
            username=username,
            password=WRONG_PASSWORD,
        )

        assert response.status_code == 401


def assert_throttled(response):

    assert response.status_code == 429

    body = response.json()

    assert body["error_code"] == "RESOURCE_LIMIT_EXCEEDED"

    assert body["detail"] == (
        "Too many authentication attempts. Try again later."
    )

    assert 1 <= body["retry_after"] <= 300

    assert int(response.headers["Retry-After"]) == (
        body["retry_after"]
    )

    assert response.headers["Cache-Control"] == "no-store"


def test_normal_authentication_preserved(environment):

    client, _ = environment

    response = login(client)

    assert response.status_code == 200

    assert response.json()["authenticated"] is True

    assert client.get("/api/auth/me").status_code == 200


def test_sixth_failed_login_returns_429(environment):

    client, _ = environment

    exhaust_username(client)

    response = login(
        client,
        password=WRONG_PASSWORD,
    )

    assert_throttled(response)


def test_throttled_request_skips_password_verification(environment):

    client, verifier = environment

    exhaust_username(client)

    assert verifier.call_count == 5

    response = login(
        client,
        password=WRONG_PASSWORD,
    )

    assert_throttled(response)

    assert verifier.call_count == 5


def test_correct_password_is_temporarily_throttled(environment):

    client, _ = environment

    exhaust_username(client)

    response = login(client)

    assert_throttled(response)

    assert "set-cookie" not in response.headers

    assert client.get("/api/auth/me").status_code == 401


def test_normalized_username_cannot_bypass_throttling(environment):

    client, _ = environment

    exhaust_username(client)

    response = login(
        client,
        username=" STUDENT1 ",
    )

    assert_throttled(response)


def test_other_account_remains_available(environment):

    client, _ = environment

    exhaust_username(client)

    response = login(
        client,
        username="student2",
    )

    assert response.status_code == 200

    assert response.json()["user"]["user_id"] == "student_002"


def test_unknown_username_has_equivalent_throttling(environment):

    client, _ = environment

    exhaust_username(client, "unknown_student")

    unknown_response = login(
        client,
        username="unknown_student",
        password=WRONG_PASSWORD,
    )

    assert_throttled(unknown_response)

    exhaust_username(client, "student1")

    known_response = login(
        client,
        username="student1",
        password=WRONG_PASSWORD,
    )

    assert_throttled(known_response)

    assert (
        known_response.json()["detail"]
        == unknown_response.json()["detail"]
    )


def test_successful_login_resets_username_failures(environment):

    client, _ = environment

    for _ in range(4):

        response = login(
            client,
            password=WRONG_PASSWORD,
        )

        assert response.status_code == 401

    assert login(client).status_code == 200

    exhaust_username(client)

    assert_throttled(
        login(client, password=WRONG_PASSWORD)
    )


def test_existing_session_survives_throttled_login(environment):

    client, _ = environment

    assert login(client).status_code == 200

    exhaust_username(client)

    assert_throttled(
        login(client, password=WRONG_PASSWORD)
    )

    session = client.get("/api/auth/me")

    assert session.status_code == 200

    assert session.json()["user"]["user_id"] == "student_001"


def test_login_recovery_after_expiration(environment, monkeypatch):

    client, _ = environment

    clock = Mock(return_value=100.0)

    monkeypatch.setattr(
        "app.security.authentication_limits.time.monotonic",
        clock,
    )

    exhaust_username(client)

    assert_throttled(login(client))

    clock.return_value = 401.0

    response = login(client)

    assert response.status_code == 200

    assert response.json()["authenticated"] is True

def test_sixth_failed_login_creates_persistent_alert(environment):

    client, _ = environment

    # Five failed attempts are allowed before throttling.
    exhaust_username(client)

    # The next attempt must be blocked.
    response = login(
        client,
        password=WRONG_PASSWORD,
    )

    assert_throttled(response)

    database_path = client.app.state.test_database_path

    # Verify that the alert was persisted.
    with closing(sqlite3.connect(database_path)) as connection:

        alerts = connection.execute(
            """
            SELECT
                alert_type,
                severity,
                source_event,
                resource_type,
                resource_id,
                status
            FROM security_alerts
            """
        ).fetchall()

    assert len(alerts) == 1

    alert = alerts[0]

    assert alert[0] == "authentication.brute_force_suspected"
    assert alert[1] == "high"
    assert alert[2] == "authentication.rate_limit"
    assert alert[3] == "source_ip_sha256"
    assert len(alert[4]) == 64
    assert alert[5] == "open"

    print("[PASS] Brute-force alert generated")
    print("[PASS] Alert persisted in test database")
    print("[PASS] Source IP represented by SHA-256 hash")
    print("[PASS] Alert severity and status verified")
    print("AUTHENTICATION_ALERT_INTEGRATION_PASSED")
