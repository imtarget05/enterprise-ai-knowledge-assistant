# API contract

Base path: `/` (no API prefix).

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| /health | GET | none | Liveness + database readiness |
| /metrics | GET | none | Prometheus metrics |
| /documents | GET | bearer | List accessible documents (ACL-filtered) |
| /documents | POST | bearer (customer/employee/admin) | Ingest a new document (version 1) |
| /documents/{id}/versions | GET | bearer (ACL) | List document versions |
| /documents/{id}/versions | POST | bearer (ACL) | Create a new version |
| /queries | POST | bearer | Hybrid RAG answer with citations |
| /eval/run | POST | bearer (employee/admin) | Run AI evaluation baseline vs improved |
| /eval/results | GET | bearer | Retrieve eval results for a run |
| /audit/events | GET | bearer (admin) | Recent audit events |

Errors use standard HTTP status codes: 401 missing/invalid token, 403 insufficient role/ACL, 404 not found, 409 conflict.
