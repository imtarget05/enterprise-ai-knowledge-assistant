# Business rules

- Documents are versioned; each new version replaces chunks and updates `current_version_id`.
- Sensitivity levels: public, internal, confidential, restricted.
- Access: principal reads a document only if any of their groups is in `allowed_groups`, or document is public, or principal is admin.
- Query refusal: returns refused when evidence below sufficiency threshold or prompt injection detected.
- Evaluation: admin/employee only; compares baseline (vector-only) vs improved (hybrid + rerank).
- Audit: append-only; denied/unauthenticated attempts are not persistently logged beyond HTTP 401/403 responses.
