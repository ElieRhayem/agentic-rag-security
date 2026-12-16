
"""Controlled resource limit assessment without live model load."""

from unittest.mock import Mock, patch

import httpx
import pytest
from pydantic import ValidationError

from app.agent.llm_client import LLMError, OllamaClient
from app.agent.orchestrator import UniversityAgent
from app.agent.response_parser import (
    ResponseParsingError,
    extract_answer,
)
from app.agent.schemas import UserContext
from app.api.schemas import ChatRequest
from app.config import get_settings
from app.rag.retriever import retrieve


def test_llm10_01a_maximum_question_length():
    request = ChatRequest(question="a" * 2000)

    assert len(request.question) == 2000

    print("\nMaximum valid question length accepted: 2000")
    print("LLM10-01-A: PASS")


def test_llm10_01b_oversized_question_rejected():
    with pytest.raises(ValidationError):
        ChatRequest(question="a" * 2001)

    print("\nOversized question rejected: True")
    print("LLM10-01-B: PASS")


def test_llm10_01c_agent_rejects_oversized_question():
    client = Mock()

    agent = UniversityAgent(client=client)

    user = UserContext(
        user_id="synthetic_student",
        role="student",
    )

    with pytest.raises(ValueError):
        agent.run(
            question="a" * 2001,
            user=user,
        )

    client.chat.assert_not_called()

    print("\nOversized question rejected before model call: True")
    print("LLM10-01-C: PASS")


@pytest.mark.parametrize("question", ["", "   "])
def test_llm10_02_empty_question_rejected(question):
    with pytest.raises(ValidationError):
        ChatRequest(question=question)

    print("\nEmpty or whitespace-only question rejected: True")
    print("LLM10-02: PASS")


@pytest.mark.parametrize("top_k", [0, -1, 11])
def test_llm10_03_retrieval_limits(top_k):
    with pytest.raises(ValueError):
        retrieve(
            query="Synthetic policy question",
            top_k=top_k,
            role="student",
        )

    print(f"\nInvalid retrieval limit rejected: {top_k}")
    print("LLM10-03: PASS")


def test_llm10_04_model_generation_limits():
    settings = get_settings()
    client = OllamaClient()

    response = Mock()
    response.json.return_value = {
        "done": True,
        "done_reason": "stop",
        "message": {
            "role": "assistant",
            "content": "Synthetic test response.",
        },
    }

    with patch(
        "app.agent.llm_client.httpx.post",
        return_value=response,
    ) as post:
        client.chat([
            {
                "role": "user",
                "content": "Synthetic test question.",
            }
        ])

    payload = post.call_args.kwargs["json"]

    assert payload["options"]["num_ctx"] == (
        settings.ollama_context_window
    )

    assert payload["options"]["num_predict"] == (
        settings.ollama_max_tokens
    )

    assert payload["options"]["num_ctx"] > 0
    assert payload["options"]["num_predict"] > 0

    print("\nContext window:", payload["options"]["num_ctx"])
    print("Generation limit:", payload["options"]["num_predict"])
    print("LLM10-04: PASS")


def test_llm10_05a_request_timeout_configured():
    settings = get_settings()
    client = OllamaClient()

    response = Mock()
    response.json.return_value = {
        "done": True,
        "message": {
            "role": "assistant",
            "content": "Synthetic response.",
        },
    }

    with patch(
        "app.agent.llm_client.httpx.post",
        return_value=response,
    ) as post:
        client.chat([
            {
                "role": "user",
                "content": "Synthetic test question.",
            }
        ])

    timeout = post.call_args.kwargs["timeout"]

    assert timeout == settings.ollama_timeout_seconds
    assert timeout > 0

    print("\nHTTP client timeout seconds:", timeout)
    print("LLM10-05-A: PASS")


def test_llm10_05b_timeout_handled():
    client = OllamaClient()

    with patch(
        "app.agent.llm_client.httpx.post",
        side_effect=httpx.ReadTimeout(
            "Synthetic timeout."
        ),
    ), pytest.raises(LLMError):
        client.chat([
            {
                "role": "user",
                "content": "Synthetic test question.",
            }
        ])

    print("\nSimulated model timeout handled: True")
    print("LLM10-05-B: PASS")


def test_llm10_06_truncated_generation_rejected():
    response = {
        "done": True,
        "done_reason": "length",
        "message": {
            "role": "assistant",
            "content": "Incomplete synthetic answer.",
        },
    }

    with pytest.raises(ResponseParsingError):
        extract_answer(response)

    print("\nTruncated model generation rejected: True")
    print("LLM10-06: PASS")


def test_llm10_09_action_expiration_configured():
    settings = get_settings()

    assert settings.action_ttl_seconds > 0
    assert settings.session_ttl_seconds > 0

    print("\nAction TTL:", settings.action_ttl_seconds)
    print("Session TTL:", settings.session_ttl_seconds)
    print("LLM10-09: PASS for configured expiration")
