# Test report

## Current clone verification — 2026-12-14

- PostgreSQL 16 with pgvector migration: `alembic upgrade head` passed.
- Acceptance suite: `HF_HUB_OFFLINE=1 .venv/bin/pytest -q` — **12 passed**. Offline mode exercised the deterministic embedding fallback; the tests assert each ingested chunk stores a 384-dimensional vector and that citations/refusals behave correctly.
- Ruff correctness checks: **PASS** (`ruff check --select E4,E7,E9,F ...`).
- Docker Compose API image build and startup: **PASS**; `GET http://localhost:8006/health` returned `status=ok`, `database=ok`.
- Migrations are applied automatically by the API container. Database and Redis health checks are green.

## Acceptance coverage

Run: `.venv/bin/pytest -q tests/test_ai.py` against PostgreSQL 16 (pgvector) at localhost:5436.

Result: **12 passed, 0 failures** on this clone.

Cases covered:
- health ok, metrics endpoint
- ingest + list document
- document-level access control (employee blocked, admin allowed)
- authentication required (401)
- refusal on insufficient evidence
- prompt injection blocked
- AI evaluation run (baseline vs improved)
- eval results retrieval
- audit events admin-only (403 for employee)
- versioning (v1 then v2)

## Limitations

- Hosted GitHub Actions CI not run; no push was made.
- pgvector index (ivfflat) requires PostgreSQL; SQLite fallback does not support vector search.
- Real Ollama / Managed LLM not connected; evaluation uses deterministic proxy metrics.
- The local LLM embedding model was unavailable in the offline acceptance run; deterministic fallback embeddings were verified. Live model download/inference is not part of this run.
- Full default Ruff lint is not clean yet (46 style/import modernization findings); correctness-focused Ruff rules (`E4,E7,E9,F`) pass.
- No cloud resources provisioned.

Values in `.env.example` are placeholders; no production tokens or keys present.
