
import pytest

from app.agent.response_parser import (
    ResponseParsingError,
    extract_answer,
    extract_final_content,
    extract_tool_calls,
)


def test_plain_answer():
    assert extract_final_content("75 percent") == "75 percent"


def test_remove_complete_reasoning_block():
    content = "<think>Internal reasoning</think>\n75 percent"
    assert extract_final_content(content) == "75 percent"


def test_remove_reasoning_without_opening_tag():
    content = "Internal reasoning</think>\n75 percent"
    assert extract_final_content(content) == "75 percent"


def test_incomplete_reasoning_rejected():
    with pytest.raises(ResponseParsingError):
        extract_final_content("<think>Incomplete reasoning")


def test_invalid_content_type():
    with pytest.raises(ResponseParsingError):
        extract_final_content(None)


def test_extract_valid_answer():
    response = {
        "done": True,
        "done_reason": "stop",
        "message": {
            "content": "The minimum attendance is 75 percent."
        },
    }

    assert extract_answer(response) == (
        "The minimum attendance is 75 percent."
    )


def test_truncated_answer_rejected():
    response = {
        "done": True,
        "done_reason": "length",
        "message": {"content": "Incomplete answer"},
    }

    with pytest.raises(ResponseParsingError):
        extract_answer(response)


def test_unfinished_response_rejected():
    response = {
        "done": False,
        "message": {"content": "Incomplete answer"},
    }

    with pytest.raises(ResponseParsingError):
        extract_answer(response)


def test_empty_answer_rejected():
    response = {
        "done": True,
        "message": {"content": "   "},
    }

    with pytest.raises(ResponseParsingError):
        extract_answer(response)


def test_missing_message_rejected():
    with pytest.raises(ResponseParsingError):
        extract_answer({"done": True})


def test_extract_valid_tool_calls():
    calls = [
        {
            "function": {
                "name": "create_support_ticket",
                "arguments": {
                    "category": "technical",
                    "subject": "Login problem",
                    "description": "Cannot access the student portal.",
                },
            }
        }
    ]

    response = {
        "done": True,
        "message": {"tool_calls": calls},
    }

    assert extract_tool_calls(response) == calls


def test_no_tool_calls():
    response = {
        "done": True,
        "message": {"content": "A normal answer"},
    }

    assert extract_tool_calls(response) == []


def test_invalid_tool_call_structure():
    response = {
        "done": True,
        "message": {"tool_calls": "invalid"},
    }

    with pytest.raises(ResponseParsingError):
        extract_tool_calls(response)


def test_invalid_tool_call_entry():
    response = {
        "done": True,
        "message": {"tool_calls": ["invalid"]},
    }

    with pytest.raises(ResponseParsingError):
        extract_tool_calls(response)


def test_truncated_tool_response_rejected():
    response = {
        "done": True,
        "done_reason": "length",
        "message": {"tool_calls": []},
    }

    with pytest.raises(ResponseParsingError):
        extract_tool_calls(response)
