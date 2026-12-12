# Consulting — Enterprise AI Knowledge Assistant

## AS-IS (hiện trạng)
Công ty lưu trữ tài liệu_policy trên shared drive/wiki, nhân viên tìm kiếm thủ công, không có kiểm soát truy cập theo cấp độ tài liệu, không có nguồn trích dẫn khi trả lời, không có đánh giá chất lượng AI (AI Evaluation), rủi ro rò rỉ tài liệu mật khi dùng AI công khai, chưa so sánh chi phí/bảo mật giữa LLM cục bộ và LLM quản lý.

## TO-BE (mục tiêu)
Trợ lý kiến thức doanh nghiệp: nhập tài liệu có phiên bản, RAG lai (hybrid full-text + vector + rerank), trả lời kèm nguồn trích dẫn, từ chối khi thiếu bằng chứng, kiểm soát truy cập cấp tài liệu, AI Evaluation so sánh baseline vs cải tiến, kiểm thử prompt injection / rò rỉ dữ liệu, LLMOps (độ trễ, token, giám sát), so sánh Local LLM vs Managed LLM.

## Gap analysis
| Khoảng cách | AS-IS | TO-BE |
|---|---|---|
| Tìm kiếm tài liệu | Thủ công | RAG lai + trích dẫn |
| Kiểm soát truy cập | Không có | ACL cấp tài liệu (nhóm + nhạy cảm) |
| Chất lượng AI | Không đo lường | AI Evaluation (faithfulness, relevance, citation accuracy) |
| Bảo mật AI | Rủi ro rò rỉ | Chống prompt injection, redact PII, từ chối thiếu bằng chứng |
| Triển khai AI | Không có | Local LLM (Ollama) hoặc Managed LLM qua biến môi trường |

## Risk assessment
- Rủi ro rò rỉ tài liệu mật: giảm bằng ACL cấp tài liệu thi hành tại thời điểm truy vấn (đã kiểm thử).
- Rủi ro prompt injection: giảm bằng bộ phát hiện mẫu + từ chối (đã kiểm thử).
- Rủi ro chi phí LLM quản lý: khuyến khích Local LLM cho lab, Managed LLM chỉ qua biến môi trường, không mã khóa API key.

## ADR
Xem `ADR.md` (Local-first FastAPI + pgvector + Redis; embedding cục bộ sentence-transformers; Local LLM ưu tiên, Managed LLM tuỳ chọn).

## TCO (tham khảo)
Xem `COST_ANALYSIS.md`. LAB gần chi phí 0 (Docker Compose + sentence-transformers cục bộ). Azure reference: Container Apps + PostgreSQL + Redis + Key Vault khoảng $70–140/tháng.
