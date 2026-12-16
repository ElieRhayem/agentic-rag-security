from functools import lru_cache
from pathlib import Path

import chromadb

from app.rag.chunker import Chunk
from app.rag.embeddings import embed_texts
from app.security.knowledge_integrity import (
    verify_ingestion_chunks,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
VECTOR_STORE_DIR = PROJECT_ROOT / "data" / "vector_store"

COLLECTION_NAME = "university_policies"


@lru_cache(maxsize=1)
def get_client():

    VECTOR_STORE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    return chromadb.PersistentClient(
        path=str(VECTOR_STORE_DIR)
    )


def get_collection():

    client = get_client()

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        },
        embedding_function=None,
    )


def store_chunks(chunks: list[Chunk]) -> int:

    if not chunks:
        raise ValueError("No chunks to store.")

    # TRUSTED_INGESTION_CHECK
    verify_ingestion_chunks(chunks)

    collection = get_collection()

    texts = [chunk.text for chunk in chunks]

    embeddings = embed_texts(texts)

    collection.upsert(
        ids=[chunk.chunk_id for chunk in chunks],
        documents=texts,
        embeddings=embeddings,
        metadatas=[
            chunk.metadata for chunk in chunks
        ],
    )

    return collection.count()


def count_chunks() -> int:

    return get_collection().count()