from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.agent.orchestrator import AgentResponse
from app.agent.schemas import CreateTicketArguments
from app.config import get_settings
from app.database.connection import (
    get_connection,
    initialize_database,
)
from app.database.tickets import create_ticket
from app.database.users import create_user
from app.main import create_app
from app.security.sessions import create_session

BASE_URL = "http://127.0.0.1:8000"

ARGUMENTS = {
    "category": "technical",
    "subject": "Synthetic resource test",
    "description": "Synthetic operation for security testing.",
}


@pytest.fixture
def resource_environment(tmp_path, monkeypatch):

    import app.main as main_module
    from app.api import chat as chat_api
    from app.security import authentication, pending_actions, sessions

    database_path = tmp_path / "resource_api_test.db"

    initialize_database(database_path)

    users = []

    for index in range(1, 4):

        user = create_user(
            user_id=f"resource_student_{index}",
            username=f"resource_student{index}",
            password="SyntheticResourcePassword2026!",
            role="student",
            database_path=database_path,
        )

        users.append(user)

    created_sessions = [
        create_session(
            user,
            database_path=database_path,
        )
        for user in users
    ]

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

    monkeypatch.setattr(
        chat_api,
        "create_pending_action",
        lambda session, tool_name, arguments:
            pending_actions.create_pending_action(
                session,
                tool_name,
                arguments,
                database_path=database_path,
            ),
    )

    monkeypatch.setattr(
        chat_api,
        "confirm_pending_action",
        lambda session, action_id:
            pending_actions.confirm_pending_action(
                session,
                action_id,
                database_path=database_path,
            ),
    )

    monkeypatch.setattr(
        chat_api,
        "cancel_pending_action",
        lambda session, action_id:
            pending_actions.cancel_pending_action(
                session,
                action_id,
                database_path=database_path,
            ),
    )

    agent = Mock()

    agent.run.return_value = AgentResponse(
        answer="Synthetic policy answer.",
    )

    agent_factory = Mock(return_value=agent)

    monkeypatch.setattr(
        chat_api,
        "UniversityAgent",
        agent_factory,
    )

    application = create_app()

    with TestClient(
        application,
        base_url=BASE_URL,
    ) as client:

        yield {
            "client": client,
            "application": application,
            "database_path": database_path,
            "users": users,
            "sessions": created_sessions,
            "agent": agent,
            "agent_factory": agent_factory,
        }


def authenticate(environment, user_index=0):

    client = environment["client"]

    created = environment["sessions"][user_index]

    client.cookies.clear()

    client.cookies.set(
        get_settings().session_cookie_name,
        created.token,
    )

    return {
        "X-CSRF-Token": created.context.csrf_token,
    }


def send_chat(environment, user_index=0):

    headers = authenticate(
        environment,
        user_index,
    )

    return environment["client"].post(
        "/api/chat",
        json={
            "question": "Synthetic university policy question."
        },
        headers=headers,
    )


def configure_proposal(environment):

    environment["agent"].run.return_value = AgentResponse(
        answer="Synthetic support operation proposed.",
        proposed_action={
            "name": "create_support_ticket",
            "arguments": ARGUMENTS.copy(),
        },
        requires_confirmation=True,
    )


def assert_resource_rejection(response):

    assert response.status_code == 429

    body = response.json()

    assert body["error_code"] == (
        "RESOURCE_LIMIT_EXCEEDED"
    )

    assert body["retry_after"] >= 1

    assert int(
        response.headers["Retry-After"]
    ) == body["retry_after"]

    assert response.headers["Cache-Control"] == (
        "no-store"
    )


def count_rows(environment, table):

    queries = {
        "tickets": "SELECT COUNT(*) FROM support_tickets",
        "pending": (
            "SELECT COUNT(*) FROM pending_actions "
            "WHERE status = 'pending'"
        ),
    }

    connection = get_connection(
        environment["database_path"]
    )

    try:
        return connection.execute(
            queries[table]
        ).fetchone()[0]
    finally:
        connection.close()


def test_normal_chat_is_allowed(resource_environment):

    response = send_chat(resource_environment)

    assert response.status_code == 200

    assert response.json()["answer"] == (
        "Synthetic policy answer."
    )

    assert resource_environment["agent"].run.call_count == 1


def test_chat_rate_limit_returns_429(resource_environment):

    for _ in range(10):

        response = send_chat(resource_environment)

        assert response.status_code == 200

    response = send_chat(resource_environment)

    assert_resource_rejection(response)


def test_rate_rejection_prevents_agent_invocation(
    resource_environment,
):

    for _ in range(10):
        assert send_chat(resource_environment).status_code == 200

    rejected = send_chat(resource_environment)

    assert_resource_rejection(rejected)

    assert resource_environment["agent"].run.call_count == 10

    assert resource_environment["agent_factory"].call_count == 10


def test_chat_rate_limits_are_independent(
    resource_environment,
):

    for _ in range(10):
        assert send_chat(resource_environment).status_code == 200

    assert_resource_rejection(
        send_chat(resource_environment)
    )

    response = send_chat(
        resource_environment,
        user_index=1,
    )

    assert response.status_code == 200


def test_user_concurrency_limit_returns_429(
    resource_environment,
):

    limiter = (
        resource_environment["application"]
        .state.chat_resource_limiter
    )

    user = resource_environment["users"][0]

    with limiter.acquire(user.user_id):

        response = send_chat(resource_environment)

        assert_resource_rejection(response)

        assert resource_environment["agent"].run.call_count == 0

    recovered = send_chat(resource_environment)

    assert recovered.status_code == 200


def test_global_concurrency_limit_returns_429(
    resource_environment,
):

    limiter = (
        resource_environment["application"]
        .state.chat_resource_limiter
    )

    first, second, _ = resource_environment["users"]

    with limiter.acquire(first.user_id), limiter.acquire(second.user_id):

        response = send_chat(
            resource_environment,
            user_index=2,
        )

        assert_resource_rejection(response)

        assert resource_environment["agent"].run.call_count == 0

    recovered = send_chat(
        resource_environment,
        user_index=2,
    )

    assert recovered.status_code == 200


def test_pending_action_quota_returns_429(
    resource_environment,
):

    configure_proposal(resource_environment)

    for _ in range(3):

        response = send_chat(resource_environment)

        assert response.status_code == 200

        assert response.json()["requires_confirmation"] is True

    rejected = send_chat(resource_environment)

    assert_resource_rejection(rejected)

    assert count_rows(
        resource_environment,
        "pending",
    ) == 3

    assert count_rows(
        resource_environment,
        "tickets",
    ) == 0


def test_cancellation_restores_pending_capacity(
    resource_environment,
):

    configure_proposal(resource_environment)

    actions = []

    for _ in range(3):

        response = send_chat(resource_environment)

        assert response.status_code == 200

        actions.append(
            response.json()["pending_action"]["action_id"]
        )

    assert_resource_rejection(
        send_chat(resource_environment)
    )

    headers = authenticate(resource_environment)

    cancelled = resource_environment["client"].post(
        f"/api/actions/{actions[0]}/cancel",
        json={},
        headers=headers,
    )

    assert cancelled.status_code == 200

    assert cancelled.json()["status"] == "cancelled"

    replacement = send_chat(resource_environment)

    assert replacement.status_code == 200

    assert count_rows(
        resource_environment,
        "pending",
    ) == 3


def test_ticket_quota_returns_429_without_side_effect(
    resource_environment,
):

    user = resource_environment["users"][0]

    for _ in range(10):

        create_ticket(
            user_id=user.user_id,
            arguments=CreateTicketArguments(
                **ARGUMENTS
            ),
            database_path=resource_environment["database_path"],
        )

    configure_proposal(resource_environment)

    proposed = send_chat(resource_environment)

    assert proposed.status_code == 200

    action_id = proposed.json()["pending_action"]["action_id"]

    headers = authenticate(resource_environment)

    response = resource_environment["client"].post(
        f"/api/actions/{action_id}/confirm",
        json={},
        headers=headers,
    )

    assert_resource_rejection(response)

    assert count_rows(
        resource_environment,
        "tickets",
    ) == 10

    connection = get_connection(
        resource_environment["database_path"]
    )

    try:

        row = connection.execute(
            """
            SELECT status
            FROM pending_actions
            WHERE action_id = ?
            """,
            (action_id,),
        ).fetchone()

        assert row["status"] == "failed"

    finally:
        connection.close()

    replay = resource_environment["client"].post(
        f"/api/actions/{action_id}/confirm",
        json={},
        headers=headers,
    )

    assert replay.status_code == 409

    assert count_rows(
        resource_environment,
        "tickets",
    ) == 10


def test_unauthenticated_chat_is_rejected(
    resource_environment,
):

    response = resource_environment["client"].post(
        "/api/chat",
        json={"question": "Synthetic question."},
    )

    assert response.status_code == 401

    assert resource_environment["agent"].run.call_count == 0


def test_missing_csrf_is_rejected_before_ai_processing(
    resource_environment,
):

    authenticate(resource_environment)

    response = resource_environment["client"].post(
        "/api/chat",
        json={"question": "Synthetic question."},
    )

    assert response.status_code == 403

    assert resource_environment["agent"].run.call_count == 0


def test_ai_failure_releases_concurrency_slot(
    resource_environment,
):

    from app.agent.llm_client import LLMError

    agent = resource_environment["agent"]

    agent.run.side_effect = LLMError(
        "Synthetic AI failure."
    )

    failed = send_chat(resource_environment)

    assert failed.status_code == 503

    agent.run.side_effect = None

    recovered = send_chat(resource_environment)

    assert recovered.status_code == 200
