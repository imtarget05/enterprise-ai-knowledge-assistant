# Cost analysis

Local infrastructure (Docker Compose): PostgreSQL + pgvector + Redis + FastAPI — runs on a single workstation/lab node, near-zero recurring cost.

Cloud reference (Azure): Container Apps Consumption (pay-per-request), Azure Database for PostgreSQL Flexible Server (B1ms for lab, D2s_v3 for production reference), Azure Cache for Redis, Azure Key Vault for secrets, Azure Monitor/Log Analytics for observability.

Estimated monthly lab cost (Azure, single region, 730 hours):
- Container Apps Consumption: ~$15–$40 (request-based)
- PostgreSQL Flexible B1ms: ~$25–$45
- Redis Basic C0: ~$15
- Key Vault Standard: ~$5 (10k operations)
- Log Analytics (30-day retention): ~$10–$20

Total lab estimate: ~$70–$140/month before egress. Production reference scales accordingly and is not provisioned in this repository.

FinOps: cost estimation documented here; budget control via Azure Budgets and container-app min/max replicas; no cloud resources provisioned without approved subscription and identity.
