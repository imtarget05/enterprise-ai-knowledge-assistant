# Security design

- Authentication: HS256 JWT with required `exp`, `sub`, `iss`, `aud`, `role`, `groups` claims; issuer/audience enforced.
- Authorization: document-level ACL (`allowed_groups`) enforced at query time; admin bypass; public documents readable by any authenticated principal.
- Input guards: prompt-injection pattern detection blocks instruction-override attempts; PII-like values (email, SSN-ish, card-ish, phone) redacted before logging/audit.
- Audit: every query, ingestion, versioning, and eval run is persisted with actor, action, entity, and allowlisted details only (no bearer tokens or raw headers).
- Secrets: never committed; `.env.example` uses placeholders; production secrets via Key Vault / secret manager.
- Data: all documents and identities are synthetic; no real customer data.

Threat model (summary):
- Prompt injection → blocked by pattern detector + refusal path.
- Data leakage across documents → prevented by document-level ACL at query time.
- Credential exposure → JWT secret not in repo; placeholders only.
