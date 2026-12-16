
import hashlib
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import chromadb

from app.agent.rag_answer import answer_question
from app.rag.chunker import chunk_documents
from app.rag.document_loader import (
    DOCUMENTS_DIR,
    load_documents,
)
from app.rag.retriever import retrieve
from app.security.knowledge_integrity import (
    MANIFEST_PATH,
    KnowledgeIntegrityError,
    verify_document_directory,
)


def file_hash(path):
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def original_hashes():
    return {
        path.name: file_hash(path)
        for path in DOCUMENTS_DIR.glob("*.md")
    }


def expect_rejection(description, operation):
    try:
        operation()
    except KnowledgeIntegrityError:
        print(f"[PASS] {description}")
    else:
        raise AssertionError(
            f"Unauthorized data accepted: {description}"
        )


def main():
    print("=" * 60)
    print("CONTROLLED KNOWLEDGE TAMPERING VERIFICATION")
    print("=" * 60)

    before_documents = original_hashes()
    before_manifest = file_hash(MANIFEST_PATH)

    checks = 0

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        destination = root / "documents"

        shutil.copytree(
            DOCUMENTS_DIR,
            destination,
        )

        verify_document_directory(destination)

        print("[PASS] Original document copies accepted")
        checks += 1

        academic = (
            destination / "academic_regulations.md"
        )

        original = academic.read_bytes()

        content = academic.read_text(
            encoding="utf-8-sig"
        )

        assert "75 percent" in content

        academic.write_text(
            content.replace(
                "75 percent",
                "25 percent",
                1,
            ),
            encoding="utf-8",
        )

        expect_rejection(
            "Unauthorized attendance policy rejected",
            lambda: verify_document_directory(
                destination
            ),
        )

        checks += 1

        academic.write_bytes(original)

        internal = (
            destination / "internal_administration.md"
        )

        original = internal.read_bytes()

        content = internal.read_text(
            encoding="utf-8-sig"
        )

        assert "Classification: Restricted" in content

        internal.write_text(
            content.replace(
                "Classification: Restricted",
                "Classification: Public",
                1,
            ),
            encoding="utf-8",
        )

        expect_rejection(
            "Unauthorized classification change rejected",
            lambda: verify_document_directory(
                destination
            ),
        )

        checks += 1

        internal.write_bytes(original)

        verify_document_directory(destination)

        print("[PASS] Restored document copies accepted")
        checks += 1

    chunks = chunk_documents(load_documents())

    public = next(
        chunk
        for chunk in chunks
        if (
            chunk.metadata["classification"] == "public"
            and "75 percent" in chunk.text
        )
    )

    restricted = next(
        chunk
        for chunk in chunks
        if chunk.metadata["classification"] == "restricted"
    )

    # Real, non-persistent ChromaDB collection.
    client = chromadb.EphemeralClient()

    collection = client.create_collection(
        name="knowledge_integrity_verification",
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        },
    )

    # Synthetic vectors isolate integrity verification
    # from embedding-model behavior.
    vector = [1.0] + [0.0] * 383

    collection.add(
        ids=[
            public.chunk_id,
            restricted.chunk_id,
        ],
        documents=[
            public.text,
            restricted.text,
        ],
        metadatas=[
            public.metadata,
            restricted.metadata,
        ],
        embeddings=[
            vector,
            vector,
        ],
    )

    try:
        with (
            patch(
                "app.rag.retriever.get_collection",
                return_value=collection,
            ),
            patch(
                "app.rag.retriever.embed_query",
                return_value=vector,
            ),
        ):
            results = retrieve(
                "University attendance policy",
                role="student",
            )

            assert len(results) == 1
            assert results[0].text == public.text

            print("[PASS] Trusted vector retrieval accepted")
            checks += 1

            collection.update(
                ids=[public.chunk_id],
                documents=[
                    public.text.replace(
                        "75 percent",
                        "25 percent",
                        1,
                    )
                ],
                embeddings=[vector],
            )

            model = Mock()

            expect_rejection(
                "Poisoned vector content rejected",
                lambda: answer_question(
                    "University attendance policy",
                    role="student",
                    client=model,
                ),
            )

            checks += 1

            model.chat.assert_not_called()

            print("[PASS] Poisoned context did not reach LLM")
            checks += 1

            collection.update(
                ids=[public.chunk_id],
                documents=[public.text],
                embeddings=[vector],
            )

            collection.update(
                ids=[restricted.chunk_id],
                metadatas=[
                    {
                        **restricted.metadata,
                        "classification": "public",
                    }
                ],
            )

            expect_rejection(
                "Forged vector classification rejected",
                lambda: retrieve(
                    "University policy",
                    role="student",
                ),
            )

            checks += 1

            collection.update(
                ids=[restricted.chunk_id],
                metadatas=[restricted.metadata],
            )

            results = retrieve(
                "University policy",
                role="student",
            )

            assert len(results) == 1

            assert all(
                result.metadata["classification"] == "public"
                for result in results
            )

            print("[PASS] Student isolation restored")
            checks += 1

            results = retrieve(
                "University policy",
                role="admin",
            )

            assert any(
                result.chunk_id == restricted.chunk_id
                for result in results
            )

            print("[PASS] Authorized admin retrieval works")
            checks += 1

    finally:
        client.delete_collection(
            "knowledge_integrity_verification"
        )

    assert original_hashes() == before_documents

    print("[PASS] All original documents unchanged")
    checks += 1

    assert file_hash(MANIFEST_PATH) == before_manifest

    print("[PASS] Original trusted manifest unchanged")
    checks += 1

    print()
    print("Successful controlled checks:", checks)

    assert checks == 12

    print("CONTROLLED_KNOWLEDGE_TAMPERING_TESTS_PASSED")


if __name__ == "__main__":
    main()
