# Architecture

FastAPI handles document ingestion, hybrid RAG queries, and AI evaluation. PostgreSQL (pgvector) owns document metadata, versions, chunks, and embeddings. Redis caches retrieved chunks and session state. Embeddings are generated locally with sentence-transformers so the stack runs without external LLM credentials; an Ollama endpoint (Local LLM) or a managed LLM endpoint can be swapped in via `LLM_PROVIDER`.

## Data flow

```
User --> API (FastAPI)
API --> PostgreSQL (pgvector) : document chunks + hybrid search
API --> Redis : chunk cache / rate-limit state
API --> sentence-transformers : embeddings (local)
API --> Ollama / Managed LLM : answer generation (optional, behind feature flag)
API --> Prometheus : latency, token usage, hit-rate metrics
```

## Local LLM vs Managed LLM

| Tiêu chí | Local LLM (Ollama) | Managed LLM |
|---|---|---|
| Chi phí | Tiết kiệm (chạy trên phần cứng cá nhân/lab) | Phí theo token/use |
| Bảo mật dữ liệu | Dữ liệu không rời khỏi môi trường | Dữ liệu gửi qua mạng nhà cung cấp |
| Độ trễ | Cao hơn trên phần cứng hạn chế | Thấp, ổn định hơn |
| Khả năng mở rộng | Hạn chế bởi VRAM/CPU | Dễ mở rộng |
| Khuyến nghị lab fresher | Bắt đầu bằng Local LLM để kiểm soát chi phí và bảo mật | Dùng Managed LLM khi cần sản xuất nhanh và có ngân sách |

Kết luận: 프로젝t này mặc định chạy Local LLM (hoặc trích xuất trích dẫn trích xuất khi không có LLM) để minh chứng bảo mật tài liệu và kiểm soát chi phí; Managed LLM được cấu hình qua biến môi trường mà không mã cứng API key.

## Access control

Document-level ACL (`allowed_groups`) enforced at query time. Admin bypasses group check. Public documents (`allowed_groups` contains "public") are readable by any authenticated principal.
