import hashlib
import hmac
import json
from pathlib import Path

from app.rag.chunker import Chunk
from app.rag.document_loader import (
    DOCUMENTS_DIR,
    Document,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MANIFEST_PATH = (
    PROJECT_ROOT
    / "data"
    / "integrity"
    / "knowledge_manifest.json"
)

TRUSTED_MANIFEST_SHA256 = (
    "84084171d941d09b9a5b23145cfb2f8ef"
    "615fb6a93db6d59653c0aa37b865acd"
)

TRUSTED_BASELINE_COMMIT = (
    "7bfeb4fc14ba0177c1be4da3fbed4b2b3b12af9f"
)


class KnowledgeIntegrityError(RuntimeError):
    """Raised when trusted knowledge verification fails."""


def normalize_document(raw: bytes) -> bytes:

    return (
        raw.decode("utf-8-sig")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .encode("utf-8")
    )


def sha256_bytes(content: bytes) -> str:

    return hashlib.sha256(content).hexdigest()


def chunk_digest(
    chunk_id: str,
    text: str,
    metadata: dict,
) -> str:

    payload = {
        "chunk_id": chunk_id,
        "text": text,
        "metadata": metadata,
    }

    serialized = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")

    return sha256_bytes(serialized)


def load_trusted_manifest() -> dict:

    try:

        raw = MANIFEST_PATH.read_bytes()

        actual_digest = sha256_bytes(raw)

        if not hmac.compare_digest(
            actual_digest,
            TRUSTED_MANIFEST_SHA256,
        ):
            raise KnowledgeIntegrityError(
                "Knowledge manifest integrity check failed."
            )

        manifest = json.loads(raw)

    except (
        OSError,
        UnicodeError,
        ValueError,
    ) as exc:

        raise KnowledgeIntegrityError(
            "Trusted knowledge manifest is unavailable."
        ) from exc

    if (
        not isinstance(manifest, dict)
        or manifest.get("schema_version") != 1
        or manifest.get("hash_algorithm") != "SHA-256"
        or manifest.get("baseline_commit")
        != TRUSTED_BASELINE_COMMIT
        or manifest.get("document_count") != 6
        or manifest.get("chunk_count") != 26
        or not isinstance(manifest.get("documents"), dict)
        or not isinstance(manifest.get("chunks"), dict)
        or len(manifest["documents"]) != 6
        or len(manifest["chunks"]) != 26
    ):

        raise KnowledgeIntegrityError(
            "Invalid trusted knowledge manifest."
        )

    return manifest


def verify_document_directory(
    directory: Path = DOCUMENTS_DIR,
) -> None:

    manifest = load_trusted_manifest()

    try:

        if not directory.is_dir():

            raise KnowledgeIntegrityError(
                "Knowledge document directory is unavailable."
            )

        paths = list(directory.iterdir())

        if any(path.is_symlink() for path in paths):

            raise KnowledgeIntegrityError(
                "Symbolic links are not permitted."
            )

        actual_files = {
            path.name
            for path in paths
            if path.is_file()
        }

        expected_files = set(manifest["documents"])

        if actual_files != expected_files:

            raise KnowledgeIntegrityError(
                "Knowledge document inventory mismatch."
            )

        for filename, record in manifest["documents"].items():

            content = normalize_document(
                (directory / filename).read_bytes()
            )

            digest = sha256_bytes(content)

            if not hmac.compare_digest(
                digest,
                record["sha256"],
            ):

                raise KnowledgeIntegrityError(
                    "Knowledge document integrity check failed."
                )

    except (OSError, UnicodeError) as exc:

        raise KnowledgeIntegrityError(
            "Knowledge document verification failed."
        ) from exc


def verify_loaded_documents(
    documents: list[Document],
) -> None:

    manifest = load_trusted_manifest()

    records = manifest["documents"]

    sources = [
        document.source
        for document in documents
    ]

    if (
        len(sources) != len(records)
        or set(sources) != set(records)
    ):

        raise KnowledgeIntegrityError(
            "Loaded document inventory mismatch."
        )

    for document in documents:

        record = records[document.source]

        digest = sha256_bytes(
            normalize_document(
                document.content.encode("utf-8")
            )
        )

        if not hmac.compare_digest(
            digest,
            record["sha256"],
        ):

            raise KnowledgeIntegrityError(
                "Loaded document content is untrusted."
            )

        if (
            document.document_id != record["document_id"]
            or document.classification
            != record["classification"]
            or document.version != record["version"]
        ):

            raise KnowledgeIntegrityError(
                "Loaded document metadata is untrusted."
            )


def _verify_chunk(
    chunk_id: str,
    text: str,
    metadata: dict,
    manifest: dict,
    role: str | None = None,
) -> None:

    if (
        not isinstance(chunk_id, str)
        or not isinstance(text, str)
        or not isinstance(metadata, dict)
    ):

        raise KnowledgeIntegrityError(
            "Invalid knowledge chunk structure."
        )

    record = manifest["chunks"].get(chunk_id)

    if record is None:

        raise KnowledgeIntegrityError(
            "Unrecognized knowledge chunk."
        )

    try:

        digest = chunk_digest(
            chunk_id,
            text,
            metadata,
        )

    except (TypeError, ValueError) as exc:

        raise KnowledgeIntegrityError(
            "Invalid knowledge chunk data."
        ) from exc

    if not hmac.compare_digest(
        digest,
        record["sha256"],
    ):

        raise KnowledgeIntegrityError(
            "Knowledge chunk integrity check failed."
        )

    if (
        metadata.get("source") != record["source"]
        or metadata.get("classification")
        != record["classification"]
    ):

        raise KnowledgeIntegrityError(
            "Knowledge chunk metadata mismatch."
        )

    if role is not None:

        if role not in {"student", "admin"}:

            raise KnowledgeIntegrityError(
                "Invalid knowledge access role."
            )

        if (
            role == "student"
            and record["classification"] != "public"
        ):

            raise KnowledgeIntegrityError(
                "Unauthorized knowledge classification."
            )


def verify_ingestion_chunks(
    chunks: list[Chunk],
) -> None:

    manifest = load_trusted_manifest()

    chunk_ids = [
        chunk.chunk_id
        for chunk in chunks
    ]

    if (
        len(chunk_ids) != len(manifest["chunks"])
        or set(chunk_ids) != set(manifest["chunks"])
    ):

        raise KnowledgeIntegrityError(
            "Ingestion chunk inventory mismatch."
        )

    for chunk in chunks:

        _verify_chunk(
            chunk.chunk_id,
            chunk.text,
            chunk.metadata,
            manifest,
        )


def verify_retrieved_chunk(
    chunk_id: str,
    text: str,
    metadata: dict,
    role: str,
) -> None:

    manifest = load_trusted_manifest()

    _verify_chunk(
        chunk_id,
        text,
        metadata,
        manifest,
        role,
    )
