# Architecture decision record

## Accepted: Local-first FastAPI + PostgreSQL + pgvector + Redis

Date: 2026-12-12. Keep FastAPI and PostgreSQL with pgvector for hybrid RAG. Use Redis for chunk caching. Embeddings generated locally via sentence-transformers so no external API key is required to run. Local LLM (Ollama) preferred over Managed LLM for cost and data-sovereignty; Managed LLM supported via environment variables only (no hard-coded keys).

## Context and consequences

One LLM provider is not hard-coded; `LLM_PROVIDER=local|managed` switches the path. This avoids vendor lock-in and keeps the demo runnable offline. pgvector index (ivfflat) requires PostgreSQL; a SQLite fallback exists only for offline schema checks, not vector search. No production tenant or LLM credentials are stored in the repository.

## Deferred

RAGAS / deep evaluation framework and real Ollama integration are deferred until P0 gates close; current evaluation uses deterministic proxy metrics (faithfulness, relevance, citation accuracy) recorded as synthetic evidence.
