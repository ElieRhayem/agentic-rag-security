from collections import Counter

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_documents
from app.rag.vector_store import store_chunks
from app.security.knowledge_integrity import (
    verify_document_directory,
    verify_ingestion_chunks,
    verify_loaded_documents,
)


def main():

    print("=" * 60)
    print("UNIVERSITY POLICY DOCUMENT INGESTION")
    print("=" * 60)

    verify_document_directory()

    print("[PASS] Trusted document directory verified")

    documents = load_documents()

    verify_loaded_documents(documents)

    print("[PASS] Loaded documents verified")

    print(f"Documents loaded: {len(documents)}")

    document_counts = Counter(
        document.classification
        for document in documents
    )

    print("Document classifications:")

    for classification, count in sorted(
        document_counts.items()
    ):
        print(f"  {classification}: {count}")

    chunks = chunk_documents(documents)

    verify_ingestion_chunks(chunks)

    print("[PASS] Trusted ingestion chunks verified")

    print(f"Chunks generated: {len(chunks)}")

    chunk_counts = Counter(
        chunk.metadata["classification"]
        for chunk in chunks
    )

    print("Chunk classifications:")

    for classification, count in sorted(
        chunk_counts.items()
    ):
        print(f"  {classification}: {count}")

    stored_count = store_chunks(chunks)

    print(f"Stored chunks: {stored_count}")

    if stored_count != len(chunks):
        raise RuntimeError(
            "Stored chunk count does not match "
            "the current document collection."
        )

    print("=" * 60)
    print("DOCUMENT_INGESTION_SUCCESSFUL")
    print("=" * 60)


if __name__ == "__main__":
    main()