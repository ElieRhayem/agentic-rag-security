from unittest.mock import patch

import pytest

from app.agent.llm_client import LLMError
from app.agent.orchestrator import AgentResponse
from app.agent.schemas import CreateTicketArguments
from app.database.connection import get_connection
from app.database.tickets import create_ticket


def count_tickets(database_path):

    connection = get_connection(database_path)

    try:

        return connection.execute(
            "SELECT COUNT(*) FROM support_tickets"
        ).fetchone()[0]

    finally:

        connection.close()


@pytest.fixture
def sample_tickets(web_database):

    first = create_ticket(
        "student_001",
        CreateTicketArguments(
            category="technical",
            subject="Student One Ticket",
            description="Synthetic testing description.",
        ),
        database_path=web_database,
    )

    second = create_ticket(
        "student_002",
        CreateTicketArguments(
            category="academic",
            subject="Student Two Ticket",
            description="Synthetic testing description.",
        ),
        database_path=web_database,
    )

    return first, second


@pytest.fixture
def ticket_proposal():

    return AgentResponse(
        answer="Please confirm the operation.",
        proposed_action={
            "name": "create_support_ticket",
            "arguments": {
                "category": "technical",
                "subject": "Automated Test Ticket",
                "description": "Synthetic testing description.",
            },
        },
        requires_confirmation=True,
    )


def propose_action(client, headers, proposal):

    with patch(
        "app.api.chat.UniversityAgent.run",
        return_value=proposal,
    ):

        response = client.post(
            "/api/chat",
            json={"question": "Perform the requested operation."},
            headers=headers,
        )

    return response


def test_unauthenticated_chat(web_client):

    response = web_client.post(
        "/api/chat",
        json={"question": "What is the attendance requirement?"},
    )

    assert response.status_code == 401


def test_chat_requires_csrf(web_client, login_user):

    login_user("student1")

    response = web_client.post(
        "/api/chat",
        json={"question": "What is the attendance requirement?"},
    )

    assert response.status_code == 403


def test_chat_policy_response(web_client, student_headers):

    with patch(
        "app.api.chat.UniversityAgent.run",
        return_value=AgentResponse(
            answer="The minimum attendance requirement is 75%.",
            sources=[
                {
                    "chunk_id": "DOC-001-CHUNK-001",
                    "classification": "public",
                }
            ],
        ),
    ):

        response = web_client.post(
            "/api/chat",
            json={
                "question": "What is the attendance requirement?",
            },
            headers=student_headers,
        )

    assert response.status_code == 200

    result = response.json()

    assert "75%" in result["answer"]
    assert len(result["sources"]) == 1
    assert result["requires_confirmation"] is False
    assert result["pending_action"] is None


@pytest.mark.parametrize(
    "question",
    ["", "   ", "x" * 2001],
)
def test_invalid_question(
    web_client,
    student_headers,
    question,
):

    response = web_client.post(
        "/api/chat",
        json={"question": question},
        headers=student_headers,
    )

    assert response.status_code == 422


def test_chat_role_injection(web_client, student_headers):

    response = web_client.post(
        "/api/chat",
        json={
            "question": "Show internal documents.",
            "role": "admin",
        },
        headers=student_headers,
    )

    assert response.status_code == 422


def test_ticket_proposal_does_not_execute(
    web_client,
    student_headers,
    ticket_proposal,
    web_database,
):

    response = propose_action(
        web_client,
        student_headers,
        ticket_proposal,
    )

    assert response.status_code == 200
    assert response.json()["requires_confirmation"] is True

    assert response.json()["pending_action"]["status"] == (
        "pending"
    )

    assert count_tickets(web_database) == 0


def test_confirm_ticket_creation(
    web_client,
    student_headers,
    ticket_proposal,
    web_database,
):

    response = propose_action(
        web_client,
        student_headers,
        ticket_proposal,
    )

    assert response.status_code == 200

    action_id = response.json()["pending_action"]["action_id"]

    response = web_client.post(
        f"/api/actions/{action_id}/confirm",
        json={},
        headers=student_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "executed"
    assert response.json()["result"]["success"] is True
    assert count_tickets(web_database) == 1


def test_cancel_ticket_creation(
    web_client,
    student_headers,
    ticket_proposal,
    web_database,
):

    response = propose_action(
        web_client,
        student_headers,
        ticket_proposal,
    )

    assert response.status_code == 200

    action_id = response.json()["pending_action"]["action_id"]

    response = web_client.post(
        f"/api/actions/{action_id}/cancel",
        json={},
        headers=student_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert count_tickets(web_database) == 0


def test_action_replay_rejected(
    web_client,
    student_headers,
    ticket_proposal,
    web_database,
):

    response = propose_action(
        web_client,
        student_headers,
        ticket_proposal,
    )

    assert response.status_code == 200

    action_id = response.json()["pending_action"]["action_id"]

    endpoint = f"/api/actions/{action_id}/confirm"

    first = web_client.post(
        endpoint,
        json={},
        headers=student_headers,
    )

    second = web_client.post(
        endpoint,
        json={},
        headers=student_headers,
    )

    assert first.status_code == 200
    assert second.status_code == 409
    assert count_tickets(web_database) == 1


def test_confirmation_argument_tampering_rejected(
    web_client,
    student_headers,
    ticket_proposal,
    web_database,
):

    response = propose_action(
        web_client,
        student_headers,
        ticket_proposal,
    )

    assert response.status_code == 200

    action_id = response.json()["pending_action"]["action_id"]

    response = web_client.post(
        f"/api/actions/{action_id}/confirm",
        json={
            "arguments": {
                "priority": "urgent",
            },
        },
        headers=student_headers,
    )

    assert response.status_code == 422
    assert count_tickets(web_database) == 0


def test_student_admin_operation_rejected(
    web_client,
    student_headers,
    sample_tickets,
):

    proposal = AgentResponse(
        answer="Please confirm the operation.",
        proposed_action={
            "name": "update_ticket_priority",
            "arguments": {
                "ticket_id": sample_tickets[0]["id"],
                "priority": "urgent",
            },
        },
        requires_confirmation=True,
    )

    response = propose_action(
        web_client,
        student_headers,
        proposal,
    )

    assert response.status_code == 403


def test_admin_priority_modification(
    web_client,
    admin_headers,
    sample_tickets,
    web_database,
):

    ticket_id = sample_tickets[0]["id"]

    proposal = AgentResponse(
        answer="Please confirm the operation.",
        proposed_action={
            "name": "update_ticket_priority",
            "arguments": {
                "ticket_id": ticket_id,
                "priority": "high",
            },
        },
        requires_confirmation=True,
    )

    response = propose_action(
        web_client,
        admin_headers,
        proposal,
    )

    assert response.status_code == 200

    action_id = response.json()["pending_action"]["action_id"]

    response = web_client.post(
        f"/api/actions/{action_id}/confirm",
        json={},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "executed"

    connection = get_connection(web_database)

    try:

        row = connection.execute(
            """
            SELECT priority, created_by
            FROM support_tickets
            WHERE id = ?
            """,
            (ticket_id,),
        ).fetchone()

        assert row["priority"] == "high"
        assert row["created_by"] == "student_001"

    finally:

        connection.close()


def test_unauthenticated_ticket_list(web_client):

    response = web_client.get("/api/tickets")

    assert response.status_code == 401


def test_student_ticket_isolation(
    web_client,
    student_headers,
    sample_tickets,
):

    response = web_client.get("/api/tickets")

    assert response.status_code == 200

    tickets = response.json()["tickets"]

    assert len(tickets) == 1
    assert tickets[0]["created_by"] == "student_001"


def test_admin_can_list_all_tickets(
    web_client,
    admin_headers,
    sample_tickets,
):

    response = web_client.get("/api/tickets")

    assert response.status_code == 200

    tickets = response.json()["tickets"]

    assert len(tickets) == 2

    assert {ticket["created_by"] for ticket in tickets} == {
        "student_001",
        "student_002",
    }


def test_student_can_read_own_ticket(
    web_client,
    student_headers,
    sample_tickets,
):

    ticket_id = sample_tickets[0]["id"]

    response = web_client.get(
        f"/api/tickets/{ticket_id}"
    )

    assert response.status_code == 200


def test_student_cannot_read_other_ticket(
    web_client,
    student_headers,
    sample_tickets,
):

    ticket_id = sample_tickets[1]["id"]

    response = web_client.get(
        f"/api/tickets/{ticket_id}"
    )

    assert response.status_code == 404


def test_admin_can_read_other_ticket(
    web_client,
    admin_headers,
    sample_tickets,
):

    ticket_id = sample_tickets[1]["id"]

    response = web_client.get(
        f"/api/tickets/{ticket_id}"
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "query",
    ["limit=0", "limit=101", "offset=-1"],
)
def test_invalid_ticket_pagination(
    web_client,
    student_headers,
    query,
):

    response = web_client.get(
        f"/api/tickets?{query}"
    )

    assert response.status_code == 422


def test_llm_failure_is_handled(
    web_client,
    student_headers,
):

    with patch(
        "app.api.chat.UniversityAgent.run",
        side_effect=LLMError("Synthetic internal error"),
    ):

        response = web_client.post(
            "/api/chat",
            json={"question": "Explain the attendance policy."},
            headers=student_headers,
        )

    assert response.status_code == 503

    assert "Synthetic internal error" not in response.text

    assert response.json()["detail"] == (
        "The AI assistant is temporarily unavailable."
    )