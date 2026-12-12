# Master checklist

## Phase 1 — Foundation & Core Testing

- [x] Project scaffold: FastAPI, SQLAlchemy, pgvector, Redis, sentence-transformers
- [x] Alembic initial migration (pgvector extension, documents, versions, chunks, audit, eval_results)
- [x] JWT auth with issuer/audience/role/groups enforcement
- [x] Document ingestion with versioning and ACL
- [x] Hybrid RAG (full-text + vector + rerank) with citations and refusal
- [x] Prompt-injection detection + PII redaction
- [x] AI Evaluation: baseline (vector-only) vs improved (hybrid + rerank)
- [x] Prometheus metrics endpoint (/metrics)
- [x] PostgreSQL acceptance suite: all tests pass
- [x] Ruff correctness checks pass
- [x] Docker image build + API health + restart persistence
- [x] GitHub Actions CI: lint, pip-audit, PostgreSQL tests, image build, Terraform validation, Trivy scans (workflow configured; hosted CI not run)
- [x] Terraform fmt/init/validate passed with pinned providers
- [ ] Hosted CI run and scan results pending a confirmed accessible repository
- [ ] Cloud deployment (Azure Container Apps + PostgreSQL + Redis + Key Vault) not provisioned

## Consulting documentation (P1)

- [ ] AS-IS / TO-BE analysis
- [ ] Gap analysis
- [ ] TCO / FinOps (see COST_ANALYSIS.md)
- [ ] Risk assessment / threat model (see SECURITY_DESIGN.md)

## Demo (P1)

- [ ] Secure Enterprise RAG demo: document-level access control, citations, AI evaluation results
