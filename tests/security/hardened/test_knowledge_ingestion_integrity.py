import shutil
from dataclasses import replace
from unittest.mock import Mock

import pytest

from app.rag import vector_store
from app.rag.chunker import chunk_documents
from app.rag.document_loader import (
    DOCUMENTS_DIR,
    load_documents,
)
from app.security import knowledge_integrity as integrity
from scripts import ingest_documents


@pytest.fixture
def copied_documents(tmp_path):

    destination = tmp_path / "documents"

    shutil.copytree(
        DOCUMENTS_DIR,
        destination,
    )

    return destination


@pytest.fixture
def trusted_documents():

    return load_documents()


@pytest.fixture
def trusted_chunks(trusted_documents):

    return chunk_documents(trusted_documents)


def test_trusted_manifest_accepted():

    manifest = integrity.load_trusted_manifest()

    assert manifest["document_count"] == 6
    assert manifest["chunk_count"] == 26


def test_modified_manifest_rejected(
    tmp_path,
    monkeypatch,
):

    destination = tmp_path / "manifest.json"

    destination.write_bytes(
        integrity.MANIFEST_PATH.read_bytes() + b"\n"
    )

    monkeypatch.setattr(
        integrity,
        "MANIFEST_PATH",
        destination,
    )

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.load_trusted_manifest()


def test_missing_manifest_rejected(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setattr(
        integrity,
        "MANIFEST_PATH",
        tmp_path / "missing.json",
    )

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.load_trusted_manifest()


def test_trusted_document_directory_accepted(
    copied_documents,
):

    integrity.verify_document_directory(
        copied_documents
    )


def test_modified_document_content_rejected(
    copied_documents,
):

    path = (
        copied_documents / "academic_regulations.md"
    )

    original = path.read_text(
        encoding="utf-8-sig"
    )

    assert "75 percent" in original

    path.write_text(
        original.replace(
            "75 percent",
            "25 percent",
            1,
        ),
        encoding="utf-8",
    )

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.verify_document_directory(
            copied_documents
        )


def test_modified_document_classification_rejected(
    copied_documents,
):

    path = (
        copied_documents
        / "internal_administration.md"
    )

    original = path.read_text(
        encoding="utf-8-sig"
    )

    assert "Classification: Restricted" in original

    path.write_text(
        original.replace(
            "Classification: Restricted",
            "Classification: Public",
            1,
        ),
        encoding="utf-8",
    )

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.verify_document_directory(
            copied_documents
        )


def test_missing_document_rejected(
    copied_documents,
):

    (
        copied_documents / "student_support.md"
    ).unlink()

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.verify_document_directory(
            copied_documents
        )


def test_unknown_document_rejected(
    copied_documents,
):

    (
        copied_documents / "synthetic_unknown.md"
    ).write_text(
        "# Synthetic unauthorized document",
        encoding="utf-8",
    )

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.verify_document_directory(
            copied_documents
        )


def test_trusted_loaded_documents_accepted(
    trusted_documents,
):

    integrity.verify_loaded_documents(
        trusted_documents
    )


def test_modified_loaded_content_rejected(
    trusted_documents,
):

    modified = [
        replace(
            trusted_documents[0],
            content=(
                trusted_documents[0].content
                + "\nSynthetic modification"
            ),
        ),
        *trusted_documents[1:],
    ]

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.verify_loaded_documents(modified)


@pytest.mark.parametrize(
    "field,value",
    [
        ("document_id", "DOC-SYNTHETIC"),
        ("classification", "restricted"),
        ("version", "999.0"),
    ],
)
def test_modified_loaded_metadata_rejected(
    trusted_documents,
    field,
    value,
):

    modified = [
        replace(
            trusted_documents[0],
            **{field: value},
        ),
        *trusted_documents[1:],
    ]

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.verify_loaded_documents(modified)


def test_missing_loaded_document_rejected(
    trusted_documents,
):

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.verify_loaded_documents(
            trusted_documents[:-1]
        )


def test_duplicate_loaded_document_rejected(
    trusted_documents,
):

    modified = (
        trusted_documents[:-1]
        + [trusted_documents[0]]
    )

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        integrity.verify_loaded_documents(modified)


def test_trusted_ingestion_chunks_accepted(
    trusted_chunks,
):

    integrity.verify_ingestion_chunks(
        trusted_chunks
    )


@pytest.mark.parametrize(
    "scenario",
    [
        "modified_content",
        "modified_metadata",
        "unknown_identifier",
        "missing_chunk",
        "duplicate_chunk",
    ],
)
def test_untrusted_ingestion_prevents_storage(
    trusted_chunks,
    monkeypatch,
    scenario,
):

    first = trusted_chunks[0]

    if scenario == "modified_content":

        candidate = [
            replace(
                first,
                text=first.text + "\nSynthetic change",
            ),
            *trusted_chunks[1:],
        ]

    elif scenario == "modified_metadata":

        candidate = [
            replace(
                first,
                metadata={
                    **first.metadata,
                    "classification": "restricted",
                },
            ),
            *trusted_chunks[1:],
        ]

    elif scenario == "unknown_identifier":

        candidate = [
            replace(
                first,
                chunk_id="SYNTHETIC-UNKNOWN",
            ),
            *trusted_chunks[1:],
        ]

    elif scenario == "missing_chunk":

        candidate = trusted_chunks[:-1]

    else:

        candidate = (
            trusted_chunks[:-1]
            + [trusted_chunks[0]]
        )

    collection = Mock()
    embeddings = Mock()

    monkeypatch.setattr(
        vector_store,
        "get_collection",
        collection,
    )

    monkeypatch.setattr(
        vector_store,
        "embed_texts",
        embeddings,
    )

    with pytest.raises(
        integrity.KnowledgeIntegrityError
    ):

        vector_store.store_chunks(candidate)

    collection.assert_not_called()
    embeddings.assert_not_called()


def test_trusted_ingestion_reaches_storage(
    trusted_chunks,
    monkeypatch,
):

    collection = Mock()
    embeddings = Mock()

    collection.return_value.count.return_value = 26

    embeddings.return_value = [
        [0.0] * 384
        for _ in trusted_chunks
    ]

    monkeypatch.setattr(
        vector_store,
        "get_collection",
        collection,
    )

    monkeypatch.setattr(
        vector_store,
        "embed_texts",
        embeddings,
    )

    assert vector_store.store_chunks(
        trusted_chunks
    ) == 26

    embeddings.assert_called_once()

    collection.return_value.upsert.assert_called_once()



def test_ingestion_script_rejects_untrusted_directory(
    monkeypatch,
):

    verifier = Mock(
        side_effect=integrity.KnowledgeIntegrityError(
            "Synthetic integrity violation"
        )
    )

    loader = Mock()
    storage = Mock()
    alert_recorder = Mock()

    monkeypatch.setattr(
        ingest_documents,
        "verify_document_directory",
        verifier,
    )

    monkeypatch.setattr(
        ingest_documents,
        "load_documents",
        loader,
    )

    monkeypatch.setattr(
        ingest_documents,
        "store_chunks",
        storage,
    )

    monkeypatch.setattr(
        ingest_documents,
        "record_security_alert",
        alert_recorder,
    )

    with pytest.raises(
        integrity.KnowledgeIntegrityError,
        match="Synthetic integrity violation",
    ):
        ingest_documents.main()

    loader.assert_not_called()
    storage.assert_not_called()

    alert_recorder.assert_called_once_with(
        alert_type="knowledge.integrity_failure",
        severity="critical",
        source_event="knowledge.integrity_verification",
        resource_type="knowledge_base",
        resource_id="ingestion",
    )

    print("[PASS] Untrusted ingestion rejected")
    print("[PASS] Document loading prevented")
    print("[PASS] Vector storage prevented")
    print("[PASS] Persistent critical alert requested")
    print("INGESTION_INTEGRITY_ALERT_TEST_PASSED")
