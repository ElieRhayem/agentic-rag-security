from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.database.connection import initialize_database
from app.database.tickets import get_ticket, list_tickets
from app.database.users import authenticate_user, create_user
from app.main import create_app
from app.security.audit import record_security_event
from app.security.pending_actions import (
    cancel_pending_action,
    confirm_pending_action,
    create_pending_action,
)
from app.security.sessions import (
    create_session,
    delete_session,
    get_session,
)

TEST_PASSWORD = "SyntheticTestPassword2026!"

BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def web_database(tmp_path):

    database_path = tmp_path / "test_web.db"

    initialize_database(database_path)

    create_user(
        "student_001",
        "student1",
        TEST_PASSWORD,
        "student",
        database_path=database_path,
    )

    create_user(
        "student_002",
        "student2",
        TEST_PASSWORD,
        "student",
        database_path=database_path,
    )

    create_user(
        "admin_001",
        "admin",
        TEST_PASSWORD,
        "admin",
        database_path=database_path,
    )

    return database_path


@pytest.fixture
def web_client(web_database):

    db = web_database

    with (
        patch("app.main.initialize_database"),
        patch("app.main.cleanup_expired_sessions"),
        patch(
            "app.api.auth.record_security_event",
            side_effect=lambda event_type,
            outcome,
            actor_user_id=None,
            resource_type=None,
            resource_id=None:
                record_security_event(
                    event_type=event_type,
                    outcome=outcome,
                    actor_user_id=actor_user_id,
                    resource_type=resource_type,
                    resource_id=resource_id,
                    database_path=db,
                ),
        ),
        patch(
            "app.security.authentication.record_security_event",
            side_effect=lambda event_type,
            outcome,
            actor_user_id=None,
            resource_type=None,
            resource_id=None:
                record_security_event(
                    event_type=event_type,
                    outcome=outcome,
                    actor_user_id=actor_user_id,
                    resource_type=resource_type,
                    resource_id=resource_id,
                    database_path=db,
                ),
        ),
        patch(
            "app.api.auth.authenticate_user",
            side_effect=lambda username, password:
                authenticate_user(
                    username,
                    password,
                    database_path=db,
                ),
        ),

        patch(
            "app.api.auth.create_session",
            side_effect=lambda user:
                create_session(user, database_path=db),
        ),

        patch(
            "app.api.auth.delete_session",
            side_effect=lambda token:
                delete_session(token, database_path=db),
        ),

        patch(
            "app.security.authentication.get_session",
            side_effect=lambda token:
                get_session(token, database_path=db),
        ),

        patch(
            "app.api.chat.create_pending_action",
            side_effect=lambda session, name, arguments:
                create_pending_action(
                    session,
                    name,
                    arguments,
                    database_path=db,
                ),
        ),

        patch(
            "app.api.chat.confirm_pending_action",
            side_effect=lambda session, action_id:
                confirm_pending_action(
                    session,
                    action_id,
                    database_path=db,
                ),
        ),

        patch(
            "app.api.chat.cancel_pending_action",
            side_effect=lambda session, action_id:
                cancel_pending_action(
                    session,
                    action_id,
                    database_path=db,
                ),
        ),

        patch(
            "app.api.tickets.list_tickets",
            side_effect=lambda user, limit=25, offset=0:
                list_tickets(
                    user,
                    limit,
                    offset,
                    database_path=db,
                ),
        ),

        patch(
            "app.api.tickets.get_ticket",
            side_effect=lambda ticket_id, user:
                get_ticket(
                    ticket_id,
                    user,
                    database_path=db,
                ),
        ),TestClient(
        create_app(),
        base_url=BASE_URL,
    ) as client
    ):

        yield client


@pytest.fixture
def login_user(web_client):

    def login(username="student1"):

        response = web_client.post(
            "/api/auth/login",
            json={
                "username": username,
                "password": TEST_PASSWORD,
            },
            headers={
                "Origin": BASE_URL,
            },
        )

        assert response.status_code == 200

        return response.json()

    return login


@pytest.fixture
def student_headers(login_user):

    session = login_user("student1")

    return {
        "X-CSRF-Token": session["csrf_token"],
    }


@pytest.fixture
def admin_headers(login_user):

    session = login_user("admin")

    return {
        "X-CSRF-Token": session["csrf_token"],
    }