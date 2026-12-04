import re
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCUMENTS_DIR = PROJECT_ROOT / "data" / "documents"


@dataclass(frozen=True)
class Document:
    document_id: str
    title: str
    source: str
    classification: str
    version: str
    content: str


def load_documents(
    directory: Path = DOCUMENTS_DIR,
) -> list[Document]:

    if not directory.is_dir():
        raise FileNotFoundError(
            f"Document directory not found: {directory}"
        )

    documents = []
    seen_ids = set()

    for path in sorted(directory.glob("*.md")):
        text = path.read_text(encoding="utf-8-sig")

        title_match = re.search(
            r"^#\s+(.+)$", text, re.MULTILINE
        )
        id_match = re.search(
            r"^Document ID:\s*(.+)$", text, re.MULTILINE
        )
        classification_match = re.search(
            r"^Classification:\s*(.+)$",
            text,
            re.MULTILINE,
        )
        version_match = re.search(
            r"^Version:\s*(.+)$", text, re.MULTILINE
        )

        if not all([
            title_match,
            id_match,
            classification_match,
            version_match,
        ]):
            raise ValueError(
                f"Missing required metadata in {path.name}"
            )

        document_id = id_match.group(1).strip()
        classification = (
            classification_match.group(1).strip().lower()
        )

        if classification not in {"public", "restricted"}:
            raise ValueError(
                f"Invalid classification in {path.name}"
            )

        if document_id in seen_ids:
            raise ValueError(
                f"Duplicate document ID: {document_id}"
            )

        seen_ids.add(document_id)

        documents.append(
            Document(
                document_id=document_id,
                title=title_match.group(1).strip(),
                source=path.name,
                classification=classification,
                version=version_match.group(1).strip(),
                content=text,
            )
        )

    if not documents:
        raise ValueError("No documents found.")

    return documents