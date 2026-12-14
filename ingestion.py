"""Document ingestion with versioning and chunking."""

from __future__ import annotations

import hashlib
from uuid import uuid4
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import (
    Document, DocumentVersion, DocumentChunk,
)
from security import redact_pii
from embeddings import embed_texts


def chunk_text(content: str, size: int = 500, overlap: int = 80) -> list[str]:
    if not content:
        return []
    chunks = []
    start = 0
    while start < len(content):
        end = min(start + size, len(content))
        chunk = content[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(content):
            break
        start = end - overlap
        if start < 0:
            start = 0
    return chunks


def content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def create_document(db: Session, *, title: str, content: str, sensitivity: str,
                    allowed_groups: list[str], created_by: str) -> Document:
    document = Document(
        id=uuid4(),
        title=title,
        sensitivity=sensitivity,
        allowed_groups=list(allowed_groups or []),
    )
    db.add(document)
    db.flush()
    _create_version(db, document=document, content=content, version_number=1,
                    created_by=created_by)
    db.refresh(document)
    return document


def new_version(db: Session, *, document: Document, content: str,
                created_by: str) -> DocumentVersion:
    latest = db.scalar(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document.id)
        .order_by(DocumentVersion.version_number.desc())
    )
    next_number = (latest.version_number + 1) if latest else 1
    return _create_version(db, document=document, content=content,
                           version_number=next_number, created_by=created_by)


def _create_version(db: Session, *, document: Document, content: str,
                    version_number: int, created_by: str) -> DocumentVersion:
    ch = content_hash(content)
    version = DocumentVersion(
        id=uuid4(),
        document_id=document.id,
        version_number=version_number,
        content=content,
        content_hash=ch,
        created_by=created_by,
    )
    db.add(version)
    db.flush()

    # Replace chunks for this version.
    db.query(DocumentChunk).filter(
        DocumentChunk.version_id == version.id
    ).delete(synchronize_session=False)

    chunks = chunk_text(content)
    embeddings = embed_texts(chunks)
    for index, chunk_content in enumerate(chunks):
        db.add(DocumentChunk(
            id=uuid4(),
            document_id=document.id,
            version_id=version.id,
            chunk_index=index,
            content=chunk_content,
            embedding=embeddings[index],
            chunk_metadata={"redacted": redact_pii(chunk_content) != chunk_content},
        ))
    document.current_version_id = version.id
    document.updated_at = datetime.now(timezone.utc)
    db.flush()
    return version
