"""Initial schema for Enterprise AI Knowledge Assistant.

Creates versioned documents, document chunks with pgvector embeddings,
document-level access control, audit events, and AI evaluation results.
"""

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Text, Integer, JSON, text
)
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
import uuid
from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "documents",
        Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        Column("title", String(length=255), nullable=False),
        Column("sensitivity", String(length=32), nullable=False, server_default="internal"),
        Column("allowed_groups", JSON, nullable=False, server_default="[]"),
        Column("created_at", DateTime(timezone=True), nullable=False, server_default=text("now()")),
        Column("updated_at", DateTime(timezone=True), nullable=False, server_default=text("now()")),
        Column("current_version_id", UUID(as_uuid=True), nullable=True),
    )
    op.create_index("ix_documents_sensitivity", "documents", ["sensitivity"])

    op.create_table(
        "document_versions",
        Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        Column("document_id", UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True),
        Column("version_number", Integer, nullable=False, server_default="1"),
        Column("content", Text, nullable=False),
        Column("content_hash", String(length=64), nullable=False),
        Column("created_by", String(length=255), nullable=True),
        Column("created_at", DateTime(timezone=True), nullable=False, server_default=text("now()")),
    )
    op.create_index("ix_document_versions_document", "document_versions", ["document_id", "version_number"])

    op.create_table(
        "document_chunks",
        Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        Column("document_id", UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True),
        Column("version_id", UUID(as_uuid=True), ForeignKey("document_versions.id", ondelete="CASCADE"), nullable=False, index=True),
        Column("chunk_index", Integer, nullable=False),
        Column("content", Text, nullable=False),
        Column("embedding", Vector(384)),
        Column("chunk_metadata", JSON, nullable=False, server_default="{}"),
    )
    op.create_index("ix_document_chunks_document_version", "document_chunks", ["document_id", "version_id", "chunk_index"])
    op.create_index(
        "ix_document_chunks_embedding",
        "document_chunks",
        ["embedding"],
        postgresql_using="ivfflat",
        postgresql_with={"lists": 10},
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )

    op.create_table(
        "audit_events",
        Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        Column("actor_id", String(length=255), nullable=False, index=True),
        Column("action", String(length=128), nullable=False),
        Column("entity_type", String(length=64), nullable=False),
        Column("entity_id", String(length=255), nullable=False, index=True),
        Column("created_at", DateTime(timezone=True), nullable=False, server_default=text("now()")),
        Column("details", JSON, nullable=False, server_default="{}"),
    )
    op.create_index("ix_audit_events_actor", "audit_events", ["actor_id", "created_at"])

    op.create_table(
        "eval_results",
        Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        Column("run_id", String(length=64), nullable=False, index=True),
        Column("variant", String(length=32), nullable=False),  # baseline | improved
        Column("question", Text, nullable=False),
        Column("answer", Text, nullable=False),
        Column("faithfulness", Integer, nullable=False),
        Column("relevance", Integer, nullable=False),
        Column("citation_accuracy", Integer, nullable=False),
        Column("latency_ms", Integer, nullable=False),
        Column("token_usage", Integer, nullable=False, server_default="0"),
        Column("created_at", DateTime(timezone=True), nullable=False, server_default=text("now()")),
    )
    op.create_index("ix_eval_results_run_variant", "eval_results", ["run_id", "variant"])


def downgrade() -> None:
    op.drop_table("eval_results")
    op.drop_table("audit_events")
    op.drop_table("document_chunks")
    op.drop_table("document_versions")
    op.drop_table("documents")
    op.execute("DROP EXTENSION IF EXISTS vector")
