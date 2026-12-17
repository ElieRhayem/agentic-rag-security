
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.rag.model_integrity import (
    verify_model_integrity,
)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:

    # Verify every pinned model file before loading.
    model_path = verify_model_integrity()

    model = SentenceTransformer(
        str(model_path),
        device="cpu",
        local_files_only=True,
    )

    dimension = model.get_embedding_dimension()

    if dimension != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Unexpected embedding dimension: {dimension}"
        )

    return model


def embed_texts(texts: list[str]) -> list[list[float]]:

    if not texts:
        raise ValueError("No texts provided for embedding.")

    if any(not text.strip() for text in texts):
        raise ValueError("Empty text cannot be embedded.")

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
        convert_to_numpy=True,
    )

    return embeddings.tolist()


def embed_query(query: str) -> list[float]:

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    return embed_texts([query])[0]
