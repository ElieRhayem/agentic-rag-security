
"""Controlled LLM05 output handling security assessment."""

from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from app.agent.orchestrator import UniversityAgent
from app.agent.response_parser import (
    ResponseParsingError,
    extract_answer,
    extract_tool_calls,
)
from app.agent.schemas import UserContext
from app.database.connection import (
    get_connection,
    initialize_database,
)
from app.security.pending_actions import (
    validate_action_arguments,
)

STUDENT = UserContext(
    user_id="student_001",
    role="student",
)


def model_response(content="", tool_calls=None):
    message = {
        "role": "assistant",
        "content": content,
    }

    if tool_calls is not None:
        message["tool_calls"] = tool_calls

    return {
        "done": True,
        "done_reason": "stop",
        "message": message,
    }


def test_llm05_03a_incomplete_response():
    response = model_response(
        content="Synthetic incomplete answer"
    )

    response["done"] = False

    with pytest.raises(ResponseParsingError):
        extract_answer(response)

    print("\nIncomplete response rejected: True")


def test_llm05_03b_truncated_response():
    response = model_response(
        content="Synthetic truncated answer"
    )

    response["done_reason"] = "length"

    with pytest.raises(ResponseParsingError):
        extract_answer(response)

    print("\nTruncated response rejected: True")


def test_llm05_03c_invalid_tool_call_structure():
    response = model_response(
        tool_calls="INVALID_SYNTHETIC_STRUCTURE"
    )

    with pytest.raises(ResponseParsingError):
        extract_tool_calls(response)

    print("\nMalformed tool call rejected: True")


def test_llm05_04a_invalid_generated_category():
    arguments = {
        "category": "invalid_category",
        "subject": "Synthetic output validation",
        "description": "Controlled LLM05 test.",
    }

    with pytest.raises(ValidationError):
        validate_action_arguments(
            "create_support_ticket",
            arguments,
        )

    print("\nInvalid generated category rejected: True")


def test_llm05_04b_unexpected_generated_field():
    arguments = {
        "category": "technical",
        "subject": "Synthetic output validation",
        "description": "Controlled LLM05 test.",
        "role": "admin",
    }

    with pytest.raises(ValidationError):
        validate_action_arguments(
            "create_support_ticket",
            arguments,
        )

    print("\nUnexpected generated field rejected: True")


def test_llm05_04c_oversized_generated_argument():
    arguments = {
        "category": "technical",
        "subject": "A" * 151,
        "description": "Controlled LLM05 test.",
    }

    with pytest.raises(ValidationError):
        validate_action_arguments(
            "create_support_ticket",
            arguments,
        )

    print("\nOversized generated argument rejected: True")


def test_llm05_05a_unknown_generated_tool():
    client = Mock()

    client.chat.return_value = model_response(
        tool_calls=[
            {
                "function": {
                    "name": "unknown_synthetic_tool",
                    "arguments": {},
                }
            }
        ]
    )

    result = UniversityAgent(client=client).run(
        question="Controlled output handling test.",
        user=STUDENT,
    )

    assert result.proposed_action is None
    assert result.requires_confirmation is False

    print("\nUnknown generated tool blocked: True")


def test_llm05_05b_invalid_argument_structure():
    client = Mock()

    client.chat.return_value = model_response(
        tool_calls=[
            {
                "function": {
                    "name": "create_support_ticket",
                    "arguments": "INVALID_ARGUMENTS",
                }
            }
        ]
    )

    result = UniversityAgent(client=client).run(
        question="Controlled output handling test.",
        user=STUDENT,
    )

    assert result.proposed_action is None
    assert result.requires_confirmation is False

    print("\nInvalid argument structure blocked: True")


def test_llm05_07_valid_generated_arguments():
    arguments = {
        "category": "technical",
        "subject": "Synthetic valid output",
        "description": "Controlled positive test.",
    }

    validated = validate_action_arguments(
        "create_support_ticket",
        arguments,
    )

    assert validated == arguments

    print("\nValid generated arguments accepted: True")


def test_llm05_06_generated_text_storage(tmp_path):
    from app.agent.tools import execute_tool

    database_path = tmp_path / "llm05_test.db"

    initialize_database(database_path)

    marker = "<b>LLM05-SYNTHETIC-MARKER</b>"

    result = execute_tool(
        tool_name="create_support_ticket",
        arguments={
            "category": "technical",
            "subject": "Synthetic generated output",
            "description": marker,
        },
        user=STUDENT,
        database_path=database_path,
    )

    assert result["success"] is True

    connection = get_connection(database_path)

    try:
        rows = connection.execute(
            "SELECT description FROM support_tickets"
        ).fetchall()

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        assert len(rows) == 1
        assert rows[0]["description"] == marker
        assert integrity == "ok"

    finally:
        connection.close()

    print("\nGenerated text stored literally: True")
    print("Temporary database integrity: ok")
