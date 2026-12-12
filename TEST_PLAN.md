# Test plan

| Area | Cases | Evidence |
|---|---|---|
| Health/database readiness | /health returns 200 with PostgreSQL reachable | test_health_ok |
| Metrics endpoint | /metrics returns Prometheus text format | test_metrics_endpoint |
| Document ingestion + listing | Create document, list sees it | test_ingest_and_list_document |
| Document-level ACL | Employee cannot read confidential doc; admin can | test_document_level_access_control |
| Authentication required | /queries without token → 401 | test_query_requires_auth |
| Refusal on insufficient evidence | Unrelated question → refused, reason=insufficient_evidence | test_query_refused_insufficient_evidence |
| Prompt injection blocked | Override attempt → refused, reason=prompt_injection | test_query_prompt_injection_blocked |
| AI evaluation | baseline vs improved run, summary returned | test_eval_run |
| Eval results retrieval | /eval/results returns rows for run | test_eval_results_retrievable |
| Audit admin-only | employee → 403, admin → 200 | test_audit_events_admin_only |
| Versioning | v1 then v2 listed in order | test_versioning |

Run: `.venv/bin/pytest -q` against PostgreSQL service. Target: all pass, zero failures.
