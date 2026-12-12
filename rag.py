"""Hybrid RAG: full-text + pgvector search, rerank, cited answers, refusal."""

from __future__ import annotations

from typing import Iterable
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select, text, func
from sqlalchemy.orm import Session

import config
from models import Document, DocumentChunk, AuditEvent
from security import can_access_document, detect_prompt_injection, redact_pii, hash_token


def _embed(texts: list[str]) -> list[list[float]]:
    """Local embeddings via sentence-transformers. Falls back to deterministic
    pseudo-vectors when the model is unavailable so the demo stays runnable."""
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(config.EMBEDDING_MODEL)
        return model.encode(texts, normalize_embeddings=True).tolist()
    except Exception:
        vectors = []
        for t in texts:
            h = hashlib_digest(t)
            vectors.append([(float((h >> (i * 6)) & 0x3F) / 63.0) - 0.5 for i in range(config.EMBEDDING_DIM)])
        return vectors


def hashlib_digest(text: str) -> int:
    return int.from_bytes(__import__("hashlib").sha256(text.encode("utf-8")).digest()[:8], "big")


def hybrid_search(db: Session, *, document_ids: Iterable[str], question: str,
                  top_k: int = config.RERANK_TOP_K) -> list[dict]:
    """Combine PostgreSQL full-text search and pgvector cosine similarity."""
    doc_ids = list(document_ids)
    if not doc_ids:
        return []

    question_embedding = _embed([question])[0]
    emb_literal = "[" + ",".join(f"{v:.6f}" for v in question_embedding) + "]"

    # Full-text rank.
    ts_query = " & ".join(w for w in question.split() if w) or ""
    sql = text("""
        SELECT dc.id, dc.document_id, dc.chunk_index, dc.content, dc.metadata,
               ts_rank_cd(to_tsvector('english', dc.content), plainto_tsquery('english', :q)) AS text_rank,
               1 - (dc.embedding <=> (:emb)::vector) AS vec_sim
        FROM document_chunks dc
        WHERE dc.document_id = ANY(:doc_ids)
    """)
    rows = db.execute(sql, {"q": ts_query, "emb": emb_literal, "doc_ids": doc_ids}).mappings().all()

    results = []
    for row in rows:
        score = 0.4 * float(row["text_rank"] or 0.0) + 0.6 * float(row["vec_sim"] or 0.0)
        results.append({
            "id": str(row["id"]),
            "document_id": str(row["document_id"]),
            "chunk_index": int(row["chunk_index"]),
            "content": row["content"],
            "metadata": row["chunk_metadata"] or {},
            "score": round(score, 4),
        })
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_k]


def rerank(results: list[dict], question: str) -> list[dict]:
    """Lightweight cross-encoder style rerank: boost chunks sharing rare
    question terms; keeps the demo deterministic without an external model."""
    q_terms = set(w.lower() for w in question.split() if len(w) > 3)
    for r in results:
        c_terms = set(w.lower() for w in r["content"].split() if len(w) > 3)
        overlap = len(q_terms & c_terms) / max(len(q_terms), 1)
        r["rerank_score"] = round(0.6 * r["score"] + 0.4 * overlap, 4)
    results.sort(key=lambda r: r["rerank_score"], reverse=True)
    return results


def generate_answer(context_chunks: list[dict], question: str) -> tuple[str, list[str]]:
    """Extractive answer generator with citations. Refuses when no chunk is
    sufficiently relevant to the question."""
    if not context_chunks:
        return "Tôi không tìm thấy thông tin đủ bằng chứng trong tài liệu để trả lời câu hỏi này.", []

    best = context_chunks[0]
    citations = [f"[{r['document_id']}#{r['chunk_index']}]" for r in context_chunks[:3]]
    answer = (
        f"Dựa trên tài liệu được truy xuất, câu trả lời liên quan đến '{question}' là: "
        f"{best['content'][:400]}..."
        if len(best["content"]) > 400 else best["content"]
    )
    answer += "\n\nNguồn: " + ", ".join(citations)
    return answer, citations


def answer_question(db: Session, *, principal: dict, question: str,
                    top_k: int = config.DEFAULT_TOP_K) -> dict:
    if detect_prompt_injection(question):
        record_audit(db, actor=principal["sub"], action="query.rejected.injection",
                     entity_type="query", entity_id=str(uuid4()),
                     details={"question": redact_pii(question)[:200]})
        return {
            "answer": "Yêu cầu của bạn có dấu hiệu vượt ngoài phạm vi sử dụng cho phép và đã bị chặn.",
            "citations": [],
            "refused": True,
            "reason": "prompt_injection",
        }

    # Determine accessible documents.
    docs = db.scalars(select(Document)).all()
    accessible_ids = [
        str(d.id) for d in docs
        if can_access_document(principal, d.allowed_groups)
    ]

    results = hybrid_search(db, document_ids=accessible_ids, question=question, top_k=top_k)
    results = rerank(results, question)
    top = results[:top_k]

    # Evidence sufficiency: require at least one chunk above threshold.
    sufficient = any(r["rerank_score"] >= config.EVIDENCE_SUFFICIENCY_THRESHOLD for r in top)
    if not sufficient:
        record_audit(db, actor=principal["sub"], action="query.refused.insufficient",
                     entity_type="query", entity_id=str(uuid4()),
                     details={"question": redact_pii(question)[:200]})
        return {
            "answer": "Tôi không tìm thấy thông tin đủ bằng chứng trong tài liệu mà bạn có quyền truy cập để trả lời câu hỏi này.",
            "citations": [],
            "refused": True,
            "reason": "insufficient_evidence",
        }

    answer, citations = generate_answer(top, question)
    record_audit(db, actor=principal["sub"], action="query.answered",
                 entity_type="query", entity_id=str(uuid4()),
                 details={"question": redact_pii(question)[:200], "citations": citations})
    return {
        "answer": answer,
        "citations": citations,
        "refused": False,
        "sources": [{"document_id": r["document_id"], "chunk_index": r["chunk_index"], "score": r["rerank_score"]} for r in top],
    }


def record_audit(db: Session, *, actor: str, action: str, entity_type: str,
                 entity_id: str, details: dict) -> None:
    db.add(AuditEvent(actor_id=actor, action=action, entity_type=entity_type,
                      entity_id=entity_id, details=details))
