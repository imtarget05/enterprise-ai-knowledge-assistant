# Enterprise AI Knowledge Assistant

Python 3.12, FastAPI, PostgreSQL + pgvector, Redis, and sentence-transformers. This is a local portfolio simulation using synthetic documents.

This project demonstrates enterprise AI engineering: document ingestion with versioning, hybrid RAG (BM25 + vector + rerank), cited answers with refusal under insufficient data, document-level access control, prompt-injection / data-leakage guards, AI evaluation (baseline vs improved), and LLMOps metrics (latency, token usage, Prometheus). A Local LLM (Ollama) vs Managed LLM comparison is provided in ARCHITECTURE.md.

Embeddings use the locally cached `sentence-transformers/all-MiniLM-L6-v2` model when available. If the model is not cached, the demo uses deterministic fallback vectors immediately. Set `EMBEDDING_MODEL_ALLOW_DOWNLOAD=true` to permit Hugging Face downloads on first use.

## Run locally

Copy `.env.example` to `.env`, then run:

```sh
docker compose up --build
```

API is on port 8006, PostgreSQL on 5436, Redis on 6380. OpenAPI docs at `/docs`. The Compose API container applies migrations at startup.

For Python development, install `requirements.txt`, run `alembic upgrade head`, then `uvicorn app:app --reload`. Seed deterministic demo documents with `python seed.py`.

## Core capabilities

- **Document ingestion** — versioned documents, sensitivity labels, document-level access control (allowed groups).
- **Hybrid RAG** — full-text (PostgreSQL `to_tsquery`) + vector (pgvector cosine similarity) + cross-encoder style rerank.
- **Answers with citations** — every answer cites source chunks; refuses when evidence is insufficient.
- **Guards** — prompt-injection detection, PII redaction, document-level authorization enforced at query time.
- **AI Evaluation** — baseline (naive vector-only RAG) vs improved (hybrid + rerank) with faithfulness, relevance, and citation-accuracy metrics.
- **LLMOps** — Prometheus metrics for latency, token usage, retrieval hit rate; `/metrics` endpoint.

## Tests

Run `pytest -q` against the PostgreSQL service. See `TEST_REPORT.md` and `MASTER_CHECKLIST.md`.

Values in `.env.example` are placeholders and must not be used as deployment credentials.
