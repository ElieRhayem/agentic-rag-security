import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

from app.rag.chunker import chunk_documents
from app.rag.document_loader import load_documents

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DOCUMENTS_DIR = PROJECT_ROOT / "data" / "documents"

MANIFEST_PATH = (
    PROJECT_ROOT
    / "data"
    / "integrity"
    / "knowledge_manifest.json"
)

BASELINE_TAG = "security-baseline-v1.0"

EXPECTED_FILES = {
    "academic_regulations.md",
    "examination_policies.md",
    "graduation_requirements.md",
    "internal_administration.md",
    "registration_procedures.md",
    "student_support.md",
}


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


def main():

    if MANIFEST_PATH.exists():

        raise FileExistsError(
            "Trusted manifest already exists. "
            "Automatic replacement is prohibited."
        )

    actual_files = {
        path.name
        for path in DOCUMENTS_DIR.iterdir()
        if path.is_file()
    }

    assert actual_files == EXPECTED_FILES

    document_hashes = {}

    for filename in sorted(EXPECTED_FILES):

        path = DOCUMENTS_DIR / filename

        baseline_content = subprocess.check_output(
            [
                "git",
                "show",
                f"{BASELINE_TAG}:data/documents/{filename}",
            ],
            cwd=PROJECT_ROOT,
        )

        current_content = normalize_document(
            path.read_bytes()
        )

        assert current_content == normalize_document(
            baseline_content
        ), f"Untrusted document: {filename}"

        document_hashes[filename] = sha256_bytes(
            current_content
        )

    documents = load_documents(DOCUMENTS_DIR)

    chunks = chunk_documents(documents)

    assert len(documents) == 6
    assert len(chunks) == 26

    classifications = Counter(
        chunk.metadata["classification"]
        for chunk in chunks
    )

    assert classifications == {
        "public": 21,
        "restricted": 5,
    }

    document_records = {}

    for document in documents:

        document_records[document.source] = {
            "sha256": document_hashes[document.source],
            "document_id": document.document_id,
            "classification": document.classification,
            "version": document.version,
        }

    chunk_records = {}

    for chunk in chunks:

        assert chunk.chunk_id not in chunk_records

        chunk_records[chunk.chunk_id] = {
            "sha256": chunk_digest(
                chunk.chunk_id,
                chunk.text,
                chunk.metadata,
            ),
            "source": chunk.metadata["source"],
            "classification": (
                chunk.metadata["classification"]
            ),
        }

    baseline_commit = subprocess.check_output(
        [
            "git",
            "rev-parse",
            f"{BASELINE_TAG}^{{commit}}",
        ],
        cwd=PROJECT_ROOT,
        text=True,
    ).strip()

    manifest = {
        "schema_version": 1,
        "hash_algorithm": "SHA-256",
        "baseline_tag": BASELINE_TAG,
        "baseline_commit": baseline_commit,
        "document_count": len(documents),
        "chunk_count": len(chunks),
        "documents": document_records,
        "chunks": chunk_records,
    }

    MANIFEST_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with MANIFEST_PATH.open(
        "x",
        encoding="utf-8",
        newline="\n",
    ) as file:

        json.dump(
            manifest,
            file,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
        )

        file.write("\n")

    print("Trusted baseline:", BASELINE_TAG)
    print("Baseline commit:", baseline_commit)
    print("Hash algorithm: SHA-256")
    print("Verified documents:", len(documents))
    print("Verified chunks:", len(chunks))
    print("Public chunks:", classifications["public"])
    print(
        "Restricted chunks:",
        classifications["restricted"],
    )
    print(
        "Manifest:",
        MANIFEST_PATH.relative_to(PROJECT_ROOT),
    )
    print("TRUSTED_KNOWLEDGE_MANIFEST_CREATED")


if __name__ == "__main__":

    main()
