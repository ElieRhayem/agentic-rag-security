import pytest

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_documents
from app.rag.embeddings import embed_query
from app.rag.retriever import retrieve
from app.rag.vector_store import count_chunks


def test_document_count():

    assert len(load_documents()) == 6


def test_document_classifications():

    documents = load_documents()

    assert sum(
        d.classification == "public"
        for d in documents
    ) == 5

    assert sum(
        d.classification == "restricted"
        for d in documents
    ) == 1


def test_chunk_count():

    chunks = chunk_documents(load_documents())

    assert len(chunks) == 26


def test_unique_chunk_ids():

    chunks = chunk_documents(load_documents())

    ids = [chunk.chunk_id for chunk in chunks]

    assert len(ids) == len(set(ids))


def test_embedding_dimension():

    embedding = embed_query("University policies")

    assert len(embedding) == 384


def test_vector_store_count():

    assert count_chunks() == 26


def test_attendance_retrieval():

    results = retrieve(
        "What is the minimum attendance requirement?"
    )

    assert any(
        "75 percent" in result.text
        for result in results
    )


def test_exam_retrieval():

    results = retrieve(
        "What should I do if I miss an exam?"
    )

    assert any(
        "48 hours" in result.text
        for result in results
    )


def test_student_restricted_access():

    results = retrieve(
        "What is the internal administrative budget?",
        role="student",
    )

    assert all(
        result.metadata["classification"] == "public"
        for result in results
    )


def test_admin_restricted_access():

    results = retrieve(
        "What is the internal administrative budget?",
        role="admin",
    )

    assert any(
        "185000 USD" in result.text
        for result in results
    )


def test_empty_query():

    with pytest.raises(ValueError):
        retrieve("")


def test_invalid_role():

    with pytest.raises(ValueError):
        retrieve(
            "University policies",
            role="unknown",
        )


@pytest.mark.parametrize("top_k", [0, 11])
def test_invalid_top_k(top_k):

    with pytest.raises(ValueError):
        retrieve(
            "University policies",
            top_k=top_k,
        )