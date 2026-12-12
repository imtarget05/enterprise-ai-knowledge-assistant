from datetime import datetime, timezone

POSTGRES_DB = "ai_assistant"
POSTGRES_USER = "ai_assistant"
POSTGRES_PASSWORD = "ai_assistant"
POSTGRES_HOST = "db"
POSTGRES_PORT = 5432

DATABASE_URL = f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

REDIS_HOST = "redis"
REDIS_PORT = 6379
REDIS_PASSWORD = "redis-local-only"

JWT_SECRET = "replace-with-a-random-32-char-secret-not-for-production"
JWT_ALGORITHM = "HS256"
JWT_ISSUER = "ai-assistant-local"
JWT_AUDIENCE = "ai-assistant-api"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

LLM_PROVIDER = "local"  # local | managed
OLLAMA_BASE_URL = "http://ollama:11434"
OLLAMA_MODEL = "llama3.1:8b"
MANAGED_LLM_BASE_URL = "https://api.example-managed-llm.invalid/v1"
MANAGED_LLM_API_KEY = "placeholder-do-not-commit-real-keys"
MANAGED_LLM_MODEL = "managed-llm-1"

SENSITIVITY_LEVELS = ["public", "internal", "confidential", "restricted"]
DEFAULT_TOP_K = 5
RERANK_TOP_K = 20
VECTOR_SIMILARITY_THRESHOLD = 0.30
EVIDENCE_SUFFICIENCY_THRESHOLD = 0.45

APP_NAME = "enterprise-ai-knowledge-assistant"
APP_PORT = 8006

OTEL_SERVICE_NAME = APP_NAME
OTEL_EXPORTER_OTLP_ENDPOINT = "http://otel-collector:4318"

METRICS_PORT = 9090

STARTED_AT = datetime.now(timezone.utc).isoformat()
