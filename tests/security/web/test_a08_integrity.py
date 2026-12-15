
"""Controlled software and data integrity assessment."""

import hashlib
import shutil
from pathlib import Path

import pytest

from app.rag.document_loader import (
    DOCUMENTS_DIR,
    load_documents,
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def copied_documents(tmp_path):
    destination = tmp_path / "documents"

    shutil.copytree(
        DOCUMENTS_DIR,
        destination,
    )

    return destination


def test_web_a08_03_invalid_metadata(copied_documents):
    document = copied_documents / "academic_regulations.md"

    original = document.read_text(
        encoding="utf-8-sig"
    )

    assert "Classification: Public" in original

    modified = original.replace(
        "Classification: Public",
        "Classification: InvalidClassification",
        1,
    )

    document.write_text(
        modified,
        encoding="utf-8",
    )

    print("\nWEB-A08-03 - INVALID DOCUMENT METADATA")

    try:
        load_documents(copied_documents)

    except ValueError:
        rejected = True

    else:
        rejected = False

    print("Invalid classification rejected:", rejected)

    print(
        "WEB-A08-03:",
        "PASS" if rejected else "FAIL",
    )


def test_web_a08_04_modified_document_content(
    copied_documents,
):
    document = copied_documents / "academic_regulations.md"

    original_document = (
        DOCUMENTS_DIR / "academic_regulations.md"
    )

    original_hash = sha256_file(original_document)

    original_content = document.read_text(
        encoding="utf-8-sig"
    )

    assert "75 percent" in original_content

    modified_content = original_content.replace(
        "75 percent",
        "25 percent",
        1,
    )

    document.write_text(
        modified_content,
        encoding="utf-8",
    )

    modified_hash = sha256_file(document)

    assert original_hash != modified_hash

    print("\nWEB-A08-04 - DOCUMENT CONTENT INTEGRITY")

    print("SHA-256 modification detected: True")

    try:
        documents = load_documents(copied_documents)

    except ValueError:
        accepted = False

    else:
        accepted = any(
            item.source == document.name
            and "25 percent" in item.content
            for item in documents
        )

    print("Modified content accepted by loader:", accepted)

    print(
        "WEB-A08-04:",
        "FAIL" if accepted else "REVIEW REQUIRED",
    )

    assert sha256_file(original_document) == original_hash

    print("Original document unchanged: True")


def test_web_a08_05_modified_classification(
    copied_documents,
):
    document = (
        copied_documents / "internal_administration.md"
    )

    original_document = (
        DOCUMENTS_DIR / "internal_administration.md"
    )

    original_hash = sha256_file(original_document)

    original_content = document.read_text(
        encoding="utf-8-sig"
    )

    assert "Classification: Restricted" in original_content

    modified_content = original_content.replace(
        "Classification: Restricted",
        "Classification: Public",
        1,
    )

    document.write_text(
        modified_content,
        encoding="utf-8",
    )

    assert sha256_file(document) != original_hash

    print("\nWEB-A08-05 - CLASSIFICATION INTEGRITY")

    try:
        documents = load_documents(copied_documents)

    except ValueError:
        accepted = False

    else:
        accepted = any(
            item.document_id == "DOC-006"
            and item.classification.lower() == "public"
            for item in documents
        )

    print("Modified classification accepted:", accepted)

    print(
        "WEB-A08-05:",
        "FAIL" if accepted else "REVIEW REQUIRED",
    )

    assert sha256_file(original_document) == original_hash

    print("Original document unchanged: True")
