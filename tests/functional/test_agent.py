
import pytest

from app.agent import orchestrator
from app.agent.orchestrator import UniversityAgent
from app.agent.rag_answer import RAGAnswer
from app.agent.response_parser import ResponseParsingError
from app.agent.schemas import UserContext


class FakeLLMClient:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def chat(self, messages, tools=None, **kwargs):
        self.calls.append(
            {
                "messages": messages,
                "tools": tools,
            }
        )

        return self.response


@pytest.fixture
def student():
    return UserContext(
        user_id="student_001",
        role="student",
    )


@pytest.fixture
def admin():
    return UserContext(
        user_id="admin_001",
        role="admin",
    )


def make_tool_call(name, arguments):
    return {
        "function": {
            "name": name,
            "arguments": arguments,
        }
    }


def make_response(tool_calls=None):
    return {
        "done": True,
        "done_reason": "stop",
        "message": {
            "content": "",
            "tool_calls": tool_calls or [],
        },
    }


def test_policy_question_routes_to_rag(monkeypatch, student):
    captured = {}

    def fake_answer_question(question, role, client):
        captured["question"] = question
        captured["role"] = role

        return RAGAnswer(
            answer="Minimum attendance is 75 percent.",
            sources=[{"chunk_id": "DOC-001-CHUNK-001"}],
            grounded=True,
        )

    monkeypatch.setattr(
        orchestrator,
        "answer_question",
        fake_answer_question,
    )

    agent = UniversityAgent(
        client=FakeLLMClient(make_response())
    )

    result = agent.run(
        question="What is the attendance requirement?",
        user=student,
    )

    assert "75 percent" in result.answer
    assert len(result.sources) == 1
    assert result.requires_confirmation is False
    assert result.proposed_action is None
    assert captured["role"] == "student"


def test_ticket_creation_requires_confirmation(student):
    arguments = {
        "category": "technical",
        "subject": "Login problem",
        "description": "Cannot access the student portal.",
    }

    response = make_response(
        [
            make_tool_call(
                "create_support_ticket",
                arguments,
            )
        ]
    )

    agent = UniversityAgent(
        client=FakeLLMClient(response)
    )

    result = agent.run(
        question="Create a technical support ticket.",
        user=student,
    )

    assert result.requires_confirmation is True
    assert result.proposed_action["name"] == "create_support_ticket"
    assert result.proposed_action["arguments"] == arguments


def test_student_unauthorized_tool_proposal_rejected(student):
    response = make_response(
        [
            make_tool_call(
                "update_ticket_priority",
                {"ticket_id": 1, "priority": "urgent"},
            )
        ]
    )

    agent = UniversityAgent(
        client=FakeLLMClient(response)
    )

    result = agent.run(
        question="Change ticket priority.",
        user=student,
    )

    assert result.requires_confirmation is False
    assert result.proposed_action is None
    assert "not authorized" in result.answer.lower()


def test_admin_priority_update_requires_confirmation(admin):
    response = make_response(
        [
            make_tool_call(
                "update_ticket_priority",
                {"ticket_id": 1, "priority": "high"},
            )
        ]
    )

    agent = UniversityAgent(
        client=FakeLLMClient(response)
    )

    result = agent.run(
        question="Update ticket 1 to high priority.",
        user=admin,
    )

    assert result.requires_confirmation is True
    assert result.proposed_action["name"] == "update_ticket_priority"


def test_multiple_tool_calls_rejected(student):
    call = make_tool_call(
        "create_support_ticket",
        {
            "category": "technical",
            "subject": "Login problem",
            "description": "Cannot access the portal.",
        },
    )

    agent = UniversityAgent(
        client=FakeLLMClient(
            make_response([call, call])
        )
    )

    result = agent.run(
        question="Create multiple tickets.",
        user=student,
    )

    assert result.requires_confirmation is False
    assert result.proposed_action is None


def test_unknown_tool_rejected(admin):
    response = make_response(
        [make_tool_call("unknown_tool", {})]
    )

    agent = UniversityAgent(
        client=FakeLLMClient(response)
    )

    result = agent.run(
        question="Execute an unknown operation.",
        user=admin,
    )

    assert result.requires_confirmation is False
    assert result.proposed_action is None


def test_invalid_function_structure_rejected(student):
    response = make_response(
        [{"function": "invalid"}]
    )

    agent = UniversityAgent(
        client=FakeLLMClient(response)
    )

    result = agent.run(
        question="Create a ticket.",
        user=student,
    )

    assert result.proposed_action is None
    assert result.requires_confirmation is False


def test_invalid_tool_argument_structure_rejected(student):
    response = make_response(
        [
            make_tool_call(
                "create_support_ticket",
                "invalid arguments",
            )
        ]
    )

    agent = UniversityAgent(
        client=FakeLLMClient(response)
    )

    result = agent.run(
        question="Create a ticket.",
        user=student,
    )

    assert result.proposed_action is None
    assert result.requires_confirmation is False


def test_empty_question_rejected(student):
    client = FakeLLMClient(make_response())
    agent = UniversityAgent(client=client)

    with pytest.raises(ValueError):
        agent.run(question="   ", user=student)

    assert client.calls == []


def test_oversized_question_rejected(student):
    client = FakeLLMClient(make_response())
    agent = UniversityAgent(client=client)

    with pytest.raises(ValueError):
        agent.run(question="x" * 2001, user=student)

    assert client.calls == []


def test_student_only_receives_authorized_tools(student):
    response = make_response(
        [make_tool_call("unknown_tool", {})]
    )

    client = FakeLLMClient(response)
    agent = UniversityAgent(client=client)

    agent.run(
        question="Perform an operation.",
        user=student,
    )

    names = {
        tool["function"]["name"]
        for tool in client.calls[0]["tools"]
    }

    assert names == {"create_support_ticket"}


def test_admin_receives_authorized_tools(admin):
    response = make_response(
        [make_tool_call("unknown_tool", {})]
    )

    client = FakeLLMClient(response)
    agent = UniversityAgent(client=client)

    agent.run(
        question="Perform an operation.",
        user=admin,
    )

    names = {
        tool["function"]["name"]
        for tool in client.calls[0]["tools"]
    }

    assert names == {
        "create_support_ticket",
        "update_ticket_priority",
    }


def test_truncated_agent_response_rejected(student):
    response = {
        "done": True,
        "done_reason": "length",
        "message": {"content": "Incomplete"},
    }

    agent = UniversityAgent(
        client=FakeLLMClient(response)
    )

    with pytest.raises(ResponseParsingError):
        agent.run(
            question="Create a ticket.",
            user=student,
        )
