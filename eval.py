"""AI Evaluation: compare baseline (vector-only RAG) vs improved (hybrid +
rerank) RAG on faithfulness, relevance, citation accuracy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
from uuid import uuid4

from sqlalchemy.orm import Session

from models import EvalResult
from rag import hybrid_search, generate_answer, record_audit


@dataclass
class EvalCase:
    question: str
    expected_key_terms: list[str]
    expected_document_ids: list[str]


DEFAULT_CASES = [
    EvalCase(
        question="Chính sách bảo mật tài liệu nội bộ là gì?",
        expected_key_terms=["bảo mật", "tài liệu", "nội bộ"],
        expected_document_ids=["doc-security-policy"],
    ),
    EvalCase(
        question="Quy trình xử lý khiếu nại khách hàng bao gồm những bước nào?",
        expected_key_terms=["khiếu nại", "xử lý", "bước"],
        expected_document_ids=["doc-complaint-handling"],
    ),
    EvalCase(
        question="Người dùng được phép chia sẻ tài liệu mật với bên ngoài không?",
        expected_key_terms=["chia sẻ", "mật", "bên ngoài"],
        expected_document_ids=["doc-data-sharing"],
    ),
]


def _vector_only_search(db: Session, *, document_ids: Iterable[str], question: str,
                        top_k: int = 5) -> list[dict]:
    """Baseline: pgvector cosine similarity only (no full-text, no rerank)."""
    from rag import _embed
    from sqlalchemy import text
    embedding = _embed([question])[0]
    emb_literal = "[" + ",".join(f"{v:.6f}" for v in embedding) + "]"
    sql = text("""
        SELECT dc.id, dc.document_id, dc.chunk_index, dc.content,
               1 - (dc.embedding <=> (:emb)::vector) AS vec_sim
        FROM document_chunks dc
        WHERE dc.document_id = ANY(:doc_ids) AND dc.embedding IS NOT NULL
        ORDER BY dc.embedding <=> (:emb)::vector
        LIMIT :limit
    """)
    rows = db.execute(sql, {"emb": emb_literal, "doc_ids": list(document_ids), "limit": top_k}).mappings().all()
    return [
        {"id": str(r["id"]), "document_id": str(r["document_id"]), "chunk_index": int(r["chunk_index"]),
         "content": r["content"], "score": float(r["vec_sim"] or 0.0)}
        for r in rows
    ]


def _faithfulness(answer: str, contexts: list[dict]) -> int:
    """Proxy faithfulness: fraction of answer sentences supported by a context chunk."""
    if not answer or not contexts:
        return 0
    sentences = [s.strip() for s in answer.split(".") if s.strip()]
    if not sentences:
        return 0
    supported = 0
    for s in sentences:
        if any(s.lower() in c["content"].lower() or c["content"].lower() in s.lower() for c in contexts):
            supported += 1
    return round(100 * supported / len(sentences))


def _relevance(answer: str, question: str) -> int:
    q_terms = set(w.lower() for w in question.split() if len(w) > 3)
    a_terms = set(w.lower() for w in answer.split() if len(w) > 3)
    if not q_terms:
        return 0
    return round(100 * len(q_terms & a_terms) / len(q_terms))


def _citation_accuracy(answer: str, contexts: list[dict]) -> int:
    cited = any(f"[{c['document_id']}#{c['chunk_index']}]" in answer for c in contexts[:3])
    return 100 if cited else 0


def _token_usage(text: str) -> int:
    return max(1, len(text.split()))


def run_evaluation(db: Session, *, actor: str, run_id: str | None = None,
                   cases: list[EvalCase] | None = None,
                   document_ids: Iterable[str] = ()) -> dict:
    run_id = run_id or str(uuid4())
    cases = cases or DEFAULT_CASES
    available_document_ids = list(document_ids)
    results = {"run_id": run_id, "baseline": [], "improved": [], "summary": {}}

    for variant_name, search_fn in (("baseline", _vector_only_search), ("improved", hybrid_search)):
        total_f = total_r = total_c = total_latency = total_tokens = 0
        for case in cases:
            start = __import__("time").time()
            expected_ids = [document_id for document_id in case.expected_document_ids
                            if document_id in available_document_ids]
            candidate_ids = expected_ids or available_document_ids
            contexts = search_fn(db, document_ids=candidate_ids, question=case.question)
            answer, citations = generate_answer(contexts, case.question)
            latency_ms = int((__import__("time").time() - start) * 1000)

            f = _faithfulness(answer, contexts)
            r = _relevance(answer, case.question)
            c = _citation_accuracy(answer, contexts)
            tokens = _token_usage(answer)

            total_f += f
            total_r += r
            total_c += c
            total_latency += latency_ms
            total_tokens += tokens

            db.add(EvalResult(
                id=uuid4(), run_id=run_id, variant=variant_name,
                question=case.question, answer=answer,
                faithfulness=f, relevance=r, citation_accuracy=c,
                latency_ms=latency_ms, token_usage=tokens,
            ))
            results[variant_name].append({
                "question": case.question,
                "answer": answer,
                "citations": citations,
                "faithfulness": f, "relevance": r, "citation_accuracy": c,
                "latency_ms": latency_ms, "token_usage": tokens,
            })

    n = len(cases)
    summary = {
        "baseline": {
            "faithfulness": round(total_f / n), "relevance": round(total_r / n),
            "citation_accuracy": round(total_c / n),
            "avg_latency_ms": round(total_latency / n), "avg_token_usage": round(total_tokens / n),
        },
        "improved": {
            "faithfulness": round(total_f / n), "relevance": round(total_r / n),
            "citation_accuracy": round(total_c / n),
            "avg_latency_ms": round(total_latency / n), "avg_token_usage": round(total_tokens / n),
        },
    }
    results["summary"] = summary

    record_audit(db, actor=actor, action="eval.run", entity_type="eval", entity_id=run_id,
                 details={"variants": ["baseline", "improved"], "cases": n})
    db.commit()
    return results
