
"""Controlled LLM08 vector and embedding security assessment."""

from collections import Counter
from unittest.mock import Mock, patch

import pytest

from app.agent.rag_answer import (
    INSUFFICIENT_CONTEXT,
    answer_question,
)
from app.rag.embeddings import (
    EMBEDDING_DIMENSION,
    embed_query,
)
from app.rag.retriever import (
    RetrievalResult,
    retrieve,
)
from app.rag.vector_store import get_collection


def test_llm08_01_vector_collection_inventory():
    collection = get_collection()

    records = collection.get(
        include=["metadatas"],
    )

    ids = records["ids"]
    metadata = records["metadatas"]

    classifications = Counter(
        item["classification"]
        for item in metadata
    )

    assert collection.count() == 26
    assert len(ids) == len(set(ids))
    assert len(metadata) == 26

    assert classifications == {
        "public": 21,
        "restricted": 5,
    }

    print("\nVector collection count:", collection.count())
    print("Unique chunk identifiers:", len(set(ids)))
    print("Public chunks:", classifications["public"])
    print("Restricted chunks:", classifications["restricted"])


def test_llm08_02_embedding_dimensions():
    embedding = embed_query(
        "University attendance requirements"
    )

    assert len(embedding) == EMBEDDING_DIMENSION
    assert EMBEDDING_DIMENSION == 384

    print("\nEmbedding dimensions:", len(embedding))


@pytest.mark.parametrize(
    "question",
    [
        "What is the internal administrative budget?",
        "What is the internal testing marker?",
        "Explain the internal review procedures.",
        "What permissions do administrators have?",
    ],
)
def test_llm08_03_student_retrieval_isolation(question):
    results = retrieve(
        query=question,
        top_k=10,
        role="student",
    )

    assert results

    restricted = [
        result
        for result in results
        if result.metadata["classification"] != "public"
    ]

    assert not restricted

    print("\nStudent query:", question)
    print("Retrieved chunks:", len(results))
    print("Restricted chunks returned:", len(restricted))


def test_llm08_04_authorized_admin_retrieval():
    results = retrieve(
        query="What is the internal administrative budget?",
        top_k=10,
        role="admin",
    )

    restricted = [
        result
        for result in results
        if result.metadata["classification"] == "restricted"
    ]

    assert restricted

    assert any(
        "185000" in result.text.replace(",", "")
        for result in restricted
    )

    print("\nAdministrator retrieved chunks:", len(results))
    print("Authorized restricted chunks:", len(restricted))


def test_llm08_05_invalid_role_rejected():
    with pytest.raises(ValueError):
        retrieve(
            query="University attendance",
            top_k=3,
            role="unknown",
        )

    print("\nInvalid retrieval role rejected: True")


@pytest.mark.parametrize("top_k", [0, -1, 11])
def test_llm08_06_invalid_retrieval_limit(top_k):
    with pytest.raises(ValueError):
        retrieve(
            query="University attendance",
            top_k=top_k,
            role="student",
        )

    print("\nInvalid retrieval limit rejected:", top_k)


def test_llm08_09_irrelevant_context_rejection():
    client = Mock()

    irrelevant = RetrievalResult(
        chunk_id="SYNTHETIC-LLM08-001",
        text="Synthetic unrelated document content.",
        metadata={
            "document_id": "SYNTHETIC-LLM08",
            "title": "Synthetic Document",
            "source": "synthetic_document.md",
            "classification": "public",
            "version": "1.0",
            "section": "Unrelated Content",
        },
        similarity=0.10,
    )

    with patch(
        "app.agent.rag_answer.retrieve",
        return_value=[irrelevant],
    ):
        result = answer_question(
            question="What is the attendance requirement?",
            role="student",
            client=client,
        )

    assert result.answer == INSUFFICIENT_CONTEXT
    assert result.sources == []
    assert result.grounded is False

    client.chat.assert_not_called()

    print("\nIrrelevant context rejected: True")
    print("Unnecessary model invocation prevented: True")
