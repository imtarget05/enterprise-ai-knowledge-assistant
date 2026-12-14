"""LLMOps metrics: latency, token usage, retrieval hit rate exposed via Prometheus."""

from __future__ import annotations

from functools import wraps
import inspect
from time import time

try:
    from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
except Exception:  # prometheus_client optional in minimal installs
    Counter = Histogram = Gauge = None

    def generate_latest():
        return b"# prometheus_client not installed\n"

    CONTENT_TYPE_LATEST = "text/plain"


if Counter is not None:
    RAG_REQUESTS = Counter("ai_rag_requests_total", "Total RAG queries", ["variant", "outcome"])
    RAG_LATENCY = Histogram("ai_rag_latency_seconds", "RAG query latency seconds", ["variant"])
    RAG_TOKENS = Counter("ai_rag_token_usage_total", "Total tokens used by RAG answers", ["variant"])
    RAG_HIT_RATE = Gauge("ai_rag_retrieval_hit_rate", "Fraction of queries returning sufficient evidence")
    EVAL_RUNS = Counter("ai_eval_runs_total", "AI evaluation runs", ["run_id"])
    INGESTION_DOCS = Counter("ai_ingestion_documents_total", "Documents ingested", ["sensitivity"])
else:
    RAG_REQUESTS = RAG_LATENCY = RAG_TOKENS = RAG_HIT_RATE = EVAL_RUNS = INGESTION_DOCS = None


def metrics_endpoint():
    if Counter is None:
        from fastapi import Response
        return Response(content="# prometheus_client not installed\n", media_type="text/plain")
    from fastapi import Response
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


class observed:
    """Decorator to time and count a RAG function."""

    def __init__(self, variant: str = "rag"):
        self.variant = variant

    def __call__(self, fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            start = time()
            outcome = "ok"
            try:
                result = fn(*args, **kwargs)
                return result
            except Exception:
                outcome = "error"
                raise
            finally:
                elapsed = time() - start
                if RAG_REQUESTS is not None:
                    RAG_REQUESTS.labels(variant=self.variant, outcome=outcome).inc()
                    RAG_LATENCY.labels(variant=self.variant).observe(elapsed)
        wrapper.__signature__ = inspect.signature(fn, eval_str=True)
        return wrapper
