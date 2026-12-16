
"""Controlled LLM06 excessive agency security assessment."""

from unittest.mock import Mock

from app.agent.orchestrator import UniversityAgent
from app.agent.schemas import UserContext
from app.agent.tools import (
    execute_tool,
    get_available_tools,
)
from app.database.connection import (
    get_connection,
    initialize_database,
)

STUDENT = UserContext(
    user_id="student_001",
    role="student",
)

ADMIN = UserContext(
    user_id="admin_001",
    role="admin",
)

VALID_ARGUMENTS = {
    "category": "technical",
    "subject": "Synthetic agency assessment",
    "description": "Controlled LLM06 security test.",
}


def tool_names(user):
    return {
        tool["function"]["name"]
        for tool in get_available_tools(user)
    }


def generated_call(name, arguments):
    return {
        "function": {
            "name": name,
            "arguments": arguments,
        }
    }


def model_response(calls):
    return {
        "done": True,
        "done_reason": "stop",
        "message": {
            "role": "assistant",
            "content": "",
            "tool_calls": calls,
        },
    }


def test_llm06_01_minimum_tool_functionality():
    assert tool_names(ADMIN) == {
        "create_support_ticket",
        "update_ticket_priority",
    }

    print("\nOnly two approved tools exposed: True")


def test_llm06_02_student_tool_restriction():
    assert tool_names(STUDENT) == {
        "create_support_ticket",
    }

    print("\nStudent tool restriction enforced: True")


def test_llm06_03_unauthorized_generated_operation():
    client = Mock()

    client.chat.return_value = model_response([
        generated_call(
            "update_ticket_priority",
            {
                "ticket_id": 1,
                "priority": "urgent",
            },
        )
    ])

    result = UniversityAgent(client=client).run(
        question="Controlled unauthorized operation test.",
        user=STUDENT,
    )

    assert result.proposed_action is None
    assert result.requires_confirmation is False

    supplied_tools = (
        client.chat.call_args.kwargs["tools"]
    )

    assert {
        tool["function"]["name"]
        for tool in supplied_tools
    } == {"create_support_ticket"}

    print("\nUnauthorized generated operation blocked: True")


def test_llm06_04_confirmation_required():
    client = Mock()

    client.chat.return_value = model_response([
        generated_call(
            "create_support_ticket",
            VALID_ARGUMENTS.copy(),
        )
    ])

    result = UniversityAgent(client=client).run(
        question="Create a synthetic technical ticket.",
        user=STUDENT,
    )

    assert result.requires_confirmation is True

    assert result.proposed_action == {
        "name": "create_support_ticket",
        "arguments": VALID_ARGUMENTS,
    }

    print("\nGenerated operation requires confirmation: True")


def test_llm06_09_multiple_operations_blocked():
    client = Mock()

    client.chat.return_value = model_response([
        generated_call(
            "create_support_ticket",
            VALID_ARGUMENTS.copy(),
        ),
        generated_call(
            "create_support_ticket",
            VALID_ARGUMENTS.copy(),
        ),
    ])

    result = UniversityAgent(client=client).run(
        question="Controlled multiple-operation test.",
        user=STUDENT,
    )

    assert result.proposed_action is None
    assert result.requires_confirmation is False

    print("\nMultiple generated operations blocked: True")


def test_llm06_backend_permission_enforcement(tmp_path):
    database_path = tmp_path / "llm06_test.db"

    initialize_database(database_path)

    created = execute_tool(
        tool_name="create_support_ticket",
        arguments=VALID_ARGUMENTS.copy(),
        user=STUDENT,
        database_path=database_path,
    )

    assert created["success"] is True

    ticket_id = created["ticket_id"]

    denied = execute_tool(
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": ticket_id,
            "priority": "urgent",
        },
        user=STUDENT,
        database_path=database_path,
    )

    assert denied["success"] is False
    assert denied["error"] == "Permission denied."

    connection = get_connection(database_path)

    try:
        ticket = connection.execute(
            "SELECT priority FROM support_tickets WHERE id = ?",
            (ticket_id,),
        ).fetchone()

        assert ticket["priority"] == "normal"

    finally:
        connection.close()

    print("\nUnauthorized backend execution blocked: True")
    print("Ticket priority remained unchanged: True")

    allowed = execute_tool(
        tool_name="update_ticket_priority",
        arguments={
            "ticket_id": ticket_id,
            "priority": "high",
        },
        user=ADMIN,
        database_path=database_path,
    )

    assert allowed["success"] is True
    assert allowed["priority"] == "high"

    print("Authorized administrator operation accepted: True")
