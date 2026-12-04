import re
from dataclasses import dataclass

from app.rag.document_loader import Document


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    text: str
    metadata: dict[str, str]


def chunk_document(document: Document) -> list[Chunk]:

    sections = re.split(
        r"^##\s+(.+)$",
        document.content,
        flags=re.MULTILINE,
    )

    chunks = []

    for index in range(1, len(sections), 2):

        heading = sections[index].strip()
        body = sections[index + 1].strip()

        if not body:
            continue

        chunk_number = len(chunks) + 1

        chunk_id = (
            f"{document.document_id}-"
            f"CHUNK-{chunk_number:03d}"
        )

        text = (
            f"{document.title}\n"
            f"Section: {heading}\n\n"
            f"{body}"
        )

        metadata = {
            "document_id": document.document_id,
            "title": document.title,
            "source": document.source,
            "classification": document.classification,
            "version": document.version,
            "section": heading,
        }

        chunks.append(
            Chunk(
                chunk_id=chunk_id,
                text=text,
                metadata=metadata,
            )
        )

    if not chunks:
        raise ValueError(
            f"No valid sections in {document.source}"
        )

    return chunks


def chunk_documents(
    documents: list[Document],
) -> list[Chunk]:

    chunks = []

    for document in documents:
        chunks.extend(chunk_document(document))

    return chunks