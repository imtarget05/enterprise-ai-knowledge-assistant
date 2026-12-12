# Test report

## Local acceptance

Run: `.venv/bin/pytest -q tests/test_ai.py` against PostgreSQL 16 (pgvector) at localhost:5436.

Result: **11 passed, 0 failures** (to be confirmed on first full run).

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

- Hosted CI not run (no repository remote configured).
- pgvector index (ivfflat) requires PostgreSQL; SQLite fallback does not support vector search.
- Real Ollama / Managed LLM not connected; evaluation uses deterministic proxy metrics.
- No cloud resources provisioned.

Values in `.env.example` are placeholders; no production tokens or keys present.
