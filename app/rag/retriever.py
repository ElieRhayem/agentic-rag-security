from dataclasses import dataclass

from app.rag.embeddings import embed_query
from app.rag.vector_store import get_collection
from app.security.knowledge_integrity import (
    load_trusted_manifest,
    verify_retrieved_chunk,
)


@dataclass(frozen=True)
class RetrievalResult:
    chunk_id: str
    text: str
    metadata: dict
    similarity: float


def retrieve(
    query: str,
    top_k: int = 3,
    role: str = "student",
) -> list[RetrievalResult]:

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if not 1 <= top_k <= 10:
        raise ValueError("top_k must be between 1 and 10.")

    if role not in {"student", "admin"}:
        raise ValueError("Invalid user role.")

    # TRUSTED_MANIFEST_CHECK
    load_trusted_manifest()

    collection = get_collection()

    if collection.count() == 0:
        return []

    query_embedding = embed_query(query)

    filters = (
        {"classification": "public"}
        if role == "student"
        else None
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        where=filters,
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    retrieved_chunks = []

    for chunk_id, text, metadata, distance in zip(
        results["ids"][0],
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):

        # RETRIEVED_CHUNK_INTEGRITY_CHECK
        verify_retrieved_chunk(
            chunk_id=chunk_id,
            text=text,
            metadata=metadata,
            role=role,
        )

        retrieved_chunks.append(
            RetrievalResult(
                chunk_id=chunk_id,
                text=text,
                metadata=metadata,
                similarity=1.0 - float(distance),
            )
        )

    return retrieved_chunks