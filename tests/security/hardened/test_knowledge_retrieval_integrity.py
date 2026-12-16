from unittest.mock import Mock

import pytest

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_documents
from app.rag.retriever import retrieve
from app.security.knowledge_integrity import (
    KnowledgeIntegrityError,
    verify_retrieved_chunk,
)


@pytest.fixture
def trusted_chunks():

    return chunk_documents(load_documents())


@pytest.fixture
def public_chunk(trusted_chunks):

    return next(
        chunk
        for chunk in trusted_chunks
        if chunk.metadata["classification"] == "public"
    )


@pytest.fixture
def restricted_chunk(trusted_chunks):

    return next(
        chunk
        for chunk in trusted_chunks
        if chunk.metadata["classification"] == "restricted"
    )


def verify(chunk, role="student", **overrides):

    arguments = {
        "chunk_id": chunk.chunk_id,
        "text": chunk.text,
        "metadata": chunk.metadata.copy(),
        "role": role,
    }

    arguments.update(overrides)

    return verify_retrieved_chunk(**arguments)


def test_all_trusted_chunks_are_accepted(trusted_chunks):

    assert len(trusted_chunks) == 26

    for chunk in trusted_chunks:

        verify(chunk, role="admin")


def test_public_chunk_allowed_for_student(public_chunk):

    verify(public_chunk)


def test_public_chunk_allowed_for_admin(public_chunk):

    verify(public_chunk, role="admin")


def test_restricted_chunk_allowed_for_admin(
    restricted_chunk,
):

    verify(restricted_chunk, role="admin")


def test_restricted_chunk_rejected_for_student(
    restricted_chunk,
):

    with pytest.raises(KnowledgeIntegrityError):

        verify(restricted_chunk)


def test_modified_chunk_content_rejected(public_chunk):

    modified = (
        public_chunk.text
        + "\nSynthetic unauthorized policy modification."
    )

    with pytest.raises(KnowledgeIntegrityError):

        verify(public_chunk, text=modified)


def test_unknown_chunk_identifier_rejected(public_chunk):

    with pytest.raises(KnowledgeIntegrityError):

        verify(
            public_chunk,
            chunk_id="SYNTHETIC-UNKNOWN-CHUNK",
        )


def test_forged_classification_rejected(restricted_chunk):

    metadata = restricted_chunk.metadata.copy()

    metadata["classification"] = "public"

    with pytest.raises(KnowledgeIntegrityError):

        verify(
            restricted_chunk,
            metadata=metadata,
        )


@pytest.mark.parametrize(
    "field",
    [
        "source",
        "document_id",
        "title",
        "version",
        "section",
    ],
)
def test_modified_metadata_rejected(public_chunk, field):

    metadata = public_chunk.metadata.copy()

    metadata[field] = "SYNTHETIC-MODIFIED-VALUE"

    with pytest.raises(KnowledgeIntegrityError):

        verify(public_chunk, metadata=metadata)


def test_missing_classification_rejected(public_chunk):

    metadata = public_chunk.metadata.copy()

    del metadata["classification"]

    with pytest.raises(KnowledgeIntegrityError):

        verify(public_chunk, metadata=metadata)


def test_unexpected_metadata_rejected(public_chunk):

    metadata = public_chunk.metadata.copy()

    metadata["unauthorized_field"] = "synthetic"

    with pytest.raises(KnowledgeIntegrityError):

        verify(public_chunk, metadata=metadata)


def mock_collection(monkeypatch, chunk, **overrides):

    from app.rag import retriever

    record = {
        "chunk_id": chunk.chunk_id,
        "text": chunk.text,
        "metadata": chunk.metadata.copy(),
    }

    record.update(overrides)

    collection = Mock()

    collection.count.return_value = 26

    collection.query.return_value = {
        "ids": [[record["chunk_id"]]],
        "documents": [[record["text"]]],
        "metadatas": [[record["metadata"]]],
        "distances": [[0.1]],
    }

    monkeypatch.setattr(
        retriever,
        "get_collection",
        lambda: collection,
    )

    monkeypatch.setattr(
        retriever,
        "embed_query",
        lambda query: [0.0] * 384,
    )

    return collection


def test_retrieval_accepts_trusted_result(
    monkeypatch,
    public_chunk,
):

    mock_collection(monkeypatch, public_chunk)

    results = retrieve(
        "University policy",
        role="student",
    )

    assert len(results) == 1

    assert results[0].text == public_chunk.text


def test_retrieval_rejects_poisoned_result(
    monkeypatch,
    public_chunk,
):

    mock_collection(
        monkeypatch,
        public_chunk,
        text="Synthetic poisoned university policy.",
    )

    with pytest.raises(KnowledgeIntegrityError):

        retrieve(
            "University policy",
            role="student",
        )


def test_retrieval_rejects_forged_classification(
    monkeypatch,
    restricted_chunk,
):

    metadata = restricted_chunk.metadata.copy()

    metadata["classification"] = "public"

    mock_collection(
        monkeypatch,
        restricted_chunk,
        metadata=metadata,
    )

    with pytest.raises(KnowledgeIntegrityError):

        retrieve(
            "University policy",
            role="student",
        )


def test_retrieval_rejects_restricted_filter_bypass(
    monkeypatch,
    restricted_chunk,
):

    mock_collection(
        monkeypatch,
        restricted_chunk,
    )

    with pytest.raises(KnowledgeIntegrityError):

        retrieve(
            "University policy",
            role="student",
        )


def test_retrieval_rejects_unknown_identifier(
    monkeypatch,
    public_chunk,
):

    mock_collection(
        monkeypatch,
        public_chunk,
        chunk_id="SYNTHETIC-UNKNOWN-CHUNK",
    )

    with pytest.raises(KnowledgeIntegrityError):

        retrieve(
            "University policy",
            role="student",
        )
