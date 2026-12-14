"""Enterprise AI Knowledge Assistant — FastAPI application.

Enterprise AI engineering surface:
- Document ingestion with versioning + pgvector chunks
- Hybrid RAG (full-text + vector + rerank) with citations and refusal
- Document-level access control (RBAC + group ACL)
- Prompt-injection / PII guards
- AI Evaluation: baseline (vector-only) vs improved (hybrid + rerank)
- LLMOps: Prometheus metrics (latency, tokens, hit rate)
- Audit trail for all queries, ingestions, and eval runs
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from uuid import UUID, uuid4
from typing import Optional, List

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

import config
from models import Base, Document, DocumentVersion, AuditEvent, EvalResult
from security import require_auth, can_access_document
from ingestion import create_document, new_version
from rag import answer_question, record_audit as rag_record_audit
from eval import run_evaluation, DEFAULT_CASES
from metrics import metrics_endpoint, observed

from sqlalchemy import create_engine

engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)
Session = __import__("sqlalchemy.orm", fromlist=["sessionmaker"]).sessionmaker(engine, expire_on_commit=False)

if engine.dialect.name == "sqlite":
    Base.metadata.create_all(engine)


# ---------------------------------------------------------------------------
# Request / response schemas
# ---------------------------------------------------------------------------

class DocumentIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=2)
    content: str = Field(min_length=10)
    sensitivity: str = Field(default="internal")
    allowed_groups: list[str] = Field(default_factory=list)


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    sensitivity: str
    allowed_groups: list[str]
    current_version: Optional[int] = None


class VersionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    version_number: int
    content_hash: str
    created_by: Optional[str]
    created_at: object


class QueryIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=5)
    top_k: int = Field(default=config.DEFAULT_TOP_K, gt=0, le=20)


class QueryOut(BaseModel):
    answer: str
    citations: list[str]
    refused: bool
    reason: Optional[str] = None
    sources: list[dict] = Field(default_factory=list)


class EvalRunIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cases: Optional[List[dict]] = None


class EvalRunOut(BaseModel):
    run_id: str
    summary: dict


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Enterprise AI Knowledge Assistant", version="0.1.0", lifespan=lifespan)


def current_principal(authorization: str | None = Header(default=None)) -> dict:
    return require_auth(authorization)


@app.get("/health")
def health():
    from sqlalchemy import text as sa_text
    with Session() as db:
        db.execute(sa_text("SELECT 1"))
    return {"status": "ok", "database": "ok", "service": config.APP_NAME, "started_at": config.STARTED_AT}


@app.get("/metrics")
def metrics():
    return metrics_endpoint()


@app.post("/documents", status_code=201, response_model=DocumentOut)
def ingest_document(payload: DocumentIn, principal: dict = Depends(current_principal)):
    if payload.sensitivity not in config.SENSITIVITY_LEVELS:
        raise HTTPException(status_code=400, detail="Invalid sensitivity level")
    with Session.begin() as db:
        document = create_document(
            db, title=payload.title, content=payload.content,
            sensitivity=payload.sensitivity, allowed_groups=payload.allowed_groups,
            created_by=principal["sub"],
        )
        rag_record_audit(db, actor=principal["sub"], action="document.ingested",
                         entity_type="document", entity_id=str(document.id),
                         details={"title": payload.title, "sensitivity": payload.sensitivity})
    from metrics import INGESTION_DOCS
    if INGESTION_DOCS is not None:
        INGESTION_DOCS.labels(sensitivity=payload.sensitivity).inc()
    return DocumentOut(
        id=str(document.id), title=document.title, sensitivity=document.sensitivity,
        allowed_groups=document.allowed_groups,
        current_version=document.current_version_id and 1,
    )


@app.get("/documents", response_model=list[DocumentOut])
def list_documents(principal: dict = Depends(current_principal)):
    with Session() as db:
        docs = []
        for d in db.scalars(select(Document)).all():
            if can_access_document(principal, d.allowed_groups):
                docs.append(DocumentOut(
                    id=str(d.id), title=d.title, sensitivity=d.sensitivity,
                    allowed_groups=d.allowed_groups,
                    current_version=1 if d.current_version_id else None,
                ))
        return docs


@app.get("/documents/{document_id}/versions", response_model=list[VersionOut])
def list_versions(document_id: str, principal: dict = Depends(current_principal)):
    with Session() as db:
        document = db.get(Document, UUID(document_id))
        if document is None:
            raise HTTPException(status_code=404, detail="Document not found")
        if not can_access_document(principal, document.allowed_groups):
            raise HTTPException(status_code=403, detail="Forbidden")
        versions = db.scalars(
            select(DocumentVersion).where(DocumentVersion.document_id == document.id).order_by(DocumentVersion.version_number)
        ).all()
        return [VersionOut(
            id=str(v.id), version_number=v.version_number, content_hash=v.content_hash,
            created_by=v.created_by, created_at=v.created_at,
        ) for v in versions]


@app.post("/documents/{document_id}/versions", status_code=201, response_model=VersionOut)
def add_version(document_id: str, payload: DocumentIn, principal: dict = Depends(current_principal)):
    with Session.begin() as db:
        document = db.get(Document, UUID(document_id))
        if document is None:
            raise HTTPException(status_code=404, detail="Document not found")
        if not can_access_document(principal, document.allowed_groups):
            raise HTTPException(status_code=403, detail="Forbidden")
        version = new_version(db, document=document, content=payload.content, created_by=principal["sub"])
        rag_record_audit(db, actor=principal["sub"], action="document.versioned",
                         entity_type="document", entity_id=document_id,
                         details={"version": version.version_number, "content_hash": version.content_hash})
    return VersionOut(
        id=str(version.id), version_number=version.version_number,
        content_hash=version.content_hash, created_by=version.created_by, created_at=version.created_at,
    )


@app.post("/queries", response_model=QueryOut)
@observed(variant="rag")
def query(payload: QueryIn, principal: dict = Depends(current_principal)):
    with Session.begin() as db:
        result = answer_question(db, principal=principal, question=payload.question, top_k=payload.top_k)
    from metrics import RAG_REQUESTS, RAG_TOKENS
    if RAG_REQUESTS is not None:
        RAG_REQUESTS.labels(variant="rag", outcome="refused" if result["refused"] else "answered").inc()
    if RAG_TOKENS is not None and not result["refused"]:
        RAG_TOKENS.labels(variant="rag").inc(len(result["answer"].split()))
    return QueryOut(
        answer=result["answer"], citations=result["citations"],
        refused=result["refused"], reason=result.get("reason"),
        sources=result.get("sources", []),
    )


@app.post("/eval/run", response_model=EvalRunOut)
def run_eval(payload: EvalRunIn, principal: dict = Depends(current_principal)):
    if principal["role"] not in {"admin", "employee"}:
        raise HTTPException(status_code=403, detail="Employee or admin role required")
    cases = None
    if payload.cases:
        cases = [type("EvalCase", (), {"question": c.get("question", ""), "expected_key_terms": c.get("expected_key_terms", []), "expected_document_ids": c.get("expected_document_ids", [])})() for c in payload.cases]
    run_id = str(uuid4())
    with Session.begin() as db:
        visible_document_ids = [
            str(document.id) for document in db.scalars(select(Document)).all()
            if can_access_document(principal, document.allowed_groups)
        ]
        summary = run_evaluation(
            db, actor=principal["sub"], run_id=run_id,
            cases=cases or DEFAULT_CASES, document_ids=visible_document_ids,
        )
    from metrics import EVAL_RUNS
    if EVAL_RUNS is not None:
        EVAL_RUNS.labels(run_id=run_id).inc()
    return EvalRunOut(run_id=run_id, summary=summary["summary"])


@app.get("/eval/results")
def eval_results(run_id: str, principal: dict = Depends(current_principal)):
    with Session() as db:
        rows = db.scalars(select(EvalResult).where(EvalResult.run_id == run_id)).all()
        return [
            {
                "variant": r.variant, "question": r.question, "answer": r.answer,
                "faithfulness": r.faithfulness, "relevance": r.relevance,
                "citation_accuracy": r.citation_accuracy,
                "latency_ms": r.latency_ms, "token_usage": r.token_usage,
            }
            for r in rows
        ]


@app.get("/audit/events")
def audit_events(principal: dict = Depends(current_principal)):
    if principal["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")
    with Session() as db:
        rows = db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(100)).all()
        return [
            {"actor_id": r.actor_id, "action": r.action, "entity_type": r.entity_type,
             "entity_id": r.entity_id, "created_at": r.created_at, "details": r.details}
            for r in rows
        ]
