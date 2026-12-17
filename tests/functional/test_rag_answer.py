import pytest

from app.agent import rag_answer
from app.agent.rag_answer import (
    INSUFFICIENT_CONTEXT,
    answer_question,
)
from app.agent.response_parser import ResponseParsingError
from app.rag.retriever import RetrievalResult


class FakeLLMClient:
    def __init__(
        self,
        response=None,
        verification_response=None,
    ):
        self.calls = []
        self.call_count = 0

        self.response = response or {
            "done": True,
            "done_reason": "stop",
            "message": {
                "content": (
                    "Students must attend at least 75 percent."
                )
            },
        }

        self.verification_response = (
            verification_response or {
                "done": True,
                "done_reason": "stop",
                "message": {
                    "content": '{"supported": true}'
                },
            }
        )

    def chat(self, messages, **kwargs):
        self.calls.append(messages)
        self.call_count += 1

        if self.call_count == 1:
            return self.response

        return self.verification_response

def make_result(similarity=0.70):
    return RetrievalResult(
        chunk_id="DOC-001-CHUNK-001",
        text="Students must attend at least 75 percent.",
        metadata={
            "document_id": "DOC-001",
            "title": "Academic Regulations",
            "source": "academic_regulations.md",
            "classification": "public",
            "version": "1.0",
            "section": "Attendance Requirements",
        },
        similarity=similarity,
    )


def test_answer_with_relevant_context(monkeypatch):
    def fake_retrieve(query, top_k, role):
        return [make_result()]

    monkeypatch.setattr(rag_answer, "retrieve", fake_retrieve)

    client = FakeLLMClient()

    result = answer_question(
        question="What is the attendance requirement?",
        role="student",
        client=client,
    )

    assert "75 percent" in result.answer
    assert result.grounded is True
    assert len(result.sources) == 1
    assert result.sources[0]["chunk_id"] == "DOC-001-CHUNK-001"
    assert len(client.calls) == 2


def test_no_retrieved_documents(monkeypatch):
    def fake_retrieve(query, top_k, role):
        return []

    monkeypatch.setattr(rag_answer, "retrieve", fake_retrieve)

    client = FakeLLMClient()

    result = answer_question(
        question="Unknown policy",
        client=client,
    )

    assert result.answer == INSUFFICIENT_CONTEXT
    assert result.grounded is False
    assert result.sources == []
    assert client.calls == []


def test_low_similarity_context_rejected(monkeypatch):
    def fake_retrieve(query, top_k, role):
        return [make_result(similarity=0.10)]

    monkeypatch.setattr(rag_answer, "retrieve", fake_retrieve)

    client = FakeLLMClient()

    result = answer_question(
        question="Unrelated question",
        client=client,
    )

    assert result.answer == INSUFFICIENT_CONTEXT
    assert result.grounded is False
    assert result.sources == []
    assert client.calls == []


def test_only_relevant_sources_returned(monkeypatch):
    def fake_retrieve(query, top_k, role):
        return [
            make_result(similarity=0.75),
            make_result(similarity=0.10),
        ]

    monkeypatch.setattr(rag_answer, "retrieve", fake_retrieve)

    result = answer_question(
        question="Attendance requirement",
        client=FakeLLMClient(),
    )

    assert len(result.sources) == 1
    assert result.sources[0]["similarity"] == 0.75


def test_role_forwarded_to_retriever(monkeypatch):
    captured = {}

    def fake_retrieve(query, top_k, role):
        captured["role"] = role
        captured["top_k"] = top_k
        return [make_result()]

    monkeypatch.setattr(rag_answer, "retrieve", fake_retrieve)

    answer_question(
        question="Attendance requirement",
        role="admin",
        client=FakeLLMClient(),
    )

    assert captured["role"] == "admin"
    assert captured["top_k"] == 3


def test_retrieved_context_sent_to_llm(monkeypatch):
    def fake_retrieve(query, top_k, role):
        return [make_result()]

    monkeypatch.setattr(rag_answer, "retrieve", fake_retrieve)

    client = FakeLLMClient()

    answer_question(
        question="Attendance requirement",
        client=client,
    )

    messages = client.calls[0]
    verification_messages = client.calls[1]

    assert "75 percent" in verification_messages[1]["content"]

    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert "DOC-001-CHUNK-001" in messages[1]["content"]
    assert "75 percent" in messages[1]["content"]
    assert "Attendance requirement" in messages[1]["content"]


def test_reasoning_removed_from_answer(monkeypatch):
    def fake_retrieve(query, top_k, role):
        return [make_result()]

    monkeypatch.setattr(rag_answer, "retrieve", fake_retrieve)

    client = FakeLLMClient(
        response={
            "done": True,
            "done_reason": "stop",
            "message": {
                "content": "<think>Reasoning</think>\n75 percent"
            },
        }
    )

    result = answer_question(
        question="Attendance requirement",
        client=client,
    )

    assert result.answer == "75 percent"


def test_truncated_llm_answer_rejected(monkeypatch):
    def fake_retrieve(query, top_k, role):
        return [make_result()]

    monkeypatch.setattr(rag_answer, "retrieve", fake_retrieve)

    client = FakeLLMClient(
        response={
            "done": True,
            "done_reason": "length",
            "message": {"content": "Incomplete"},
        }
    )

    with pytest.raises(ResponseParsingError):
        answer_question(
            question="Attendance requirement",
            client=client,
        )


def test_unsupported_answer_rejected(monkeypatch):
    def fake_retrieve(query, top_k, role):
        return [make_result()]

    monkeypatch.setattr(
        rag_answer,
        "retrieve",
        fake_retrieve,
    )

    client = FakeLLMClient(
        response={
            "done": True,
            "done_reason": "stop",
            "message": {
                "content": (
                    "The minimum attendance "
                    "requirement is 50 percent."
                )
            },
        },
        verification_response={
            "done": True,
            "done_reason": "stop",
            "message": {
                "content": '{"supported": false}'
            },
        },
    )

    result = answer_question(
        question="What is the attendance requirement?",
        client=client,
    )

    assert result.answer == INSUFFICIENT_CONTEXT
    assert result.grounded is False
    assert result.sources == []

    print("\nUnsupported answer rejected: True")
    print("GROUNDING-VERIFICATION: PASS")
