from datetime import datetime, timezone
import os

from dotenv import load_dotenv

load_dotenv()

POSTGRES_DB = os.getenv("POSTGRES_DB", "ai_assistant")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ai_assistant")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "ai_assistant")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "db")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}",
)

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "redis-local-only")

JWT_SECRET = os.getenv("JWT_SECRET", "replace-with-a-random-32-char-secret-not-for-production")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ISSUER = os.getenv("JWT_ISSUER", "ai-assistant-local")
JWT_AUDIENCE = os.getenv("JWT_AUDIENCE", "ai-assistant-api")

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
EMBEDDING_MODEL_ALLOW_DOWNLOAD = os.getenv("EMBEDDING_MODEL_ALLOW_DOWNLOAD", "false").lower() == "true"
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "384"))

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "local")  # local | managed
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
MANAGED_LLM_BASE_URL = os.getenv("MANAGED_LLM_BASE_URL", "https://api.example-managed-llm.invalid/v1")
MANAGED_LLM_API_KEY = os.getenv("MANAGED_LLM_API_KEY", "placeholder-do-not-commit-real-keys")
MANAGED_LLM_MODEL = os.getenv("MANAGED_LLM_MODEL", "managed-llm-1")

SENSITIVITY_LEVELS = [value.strip() for value in os.getenv(
    "SENSITIVITY_LEVELS", "public,internal,confidential,restricted"
).split(",") if value.strip()]
DEFAULT_TOP_K = int(os.getenv("DEFAULT_TOP_K", "5"))
RERANK_TOP_K = int(os.getenv("RERANK_TOP_K", "20"))
VECTOR_SIMILARITY_THRESHOLD = float(os.getenv("VECTOR_SIMILARITY_THRESHOLD", "0.30"))
EVIDENCE_SUFFICIENCY_THRESHOLD = float(os.getenv("EVIDENCE_SUFFICIENCY_THRESHOLD", "0.45"))

APP_NAME = os.getenv("APP_NAME", "enterprise-ai-knowledge-assistant")
APP_PORT = int(os.getenv("APP_PORT", "8006"))

OTEL_SERVICE_NAME = os.getenv("OTEL_SERVICE_NAME", APP_NAME)
OTEL_EXPORTER_OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4318")

METRICS_PORT = int(os.getenv("METRICS_PORT", "9090"))

STARTED_AT = datetime.now(timezone.utc).isoformat()
