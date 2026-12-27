# 02 — SYSTEM ARCHITECTURE & DATA FLOW

## 1. Kiến trúc tổng thể (0 VND Tier)

```text
[Browser / Next.js 15+ App Router (Vercel Hobby)]
   ├── Public Pages (/ , /courses , /placement , /lessons , /resources , /learning-method)
   ├── Auth Pages (/auth/login , /auth/register , /auth/reset-password) -> Supabase Auth
   ├── Role Portals (/portal/student , /portal/teacher , /portal/admin) -> AuthGuard + StudentActivationGate
   └── API Gateway (/api/v1/[...path]/route.ts) -> Proxy-first tới FastAPI (X-ZIM-Gateway-Mode)
          │
          ▼
[FastAPI Backend (services/ai_knowledge/app.py)]
   ├── Auth & RBAC: auth_service.py (verify_supabase_jwt -> email_verified + public.user_roles)
   ├── Activation: activation_service.py (Single-authoritative: supabase RPC hoặc sqlite local)
   ├── Six Product AI Agents: agent_core.py + skill_registry.py + permission_policy.py + product_agents_suite.py
   ├── Academic & Business Ops: business_operations_service.py, scheduling_service.py, hybrid_platform_service.py
   └── RAG Knowledge: knowledge_service.py (ChromaDB 384d ONNX local snapshot / pgvector)
          │
          ▼
[Supabase Cloud PostgreSQL 17.12 (nyljdgkmmfuthfioyscx)]
   ├── Auth (JWT + Gmail SMTP)
   ├── Core Academic, Orders, Classes, RLS
   └── Planned Additive Migrations: 202611280001 (chat), 202612010001 (activation)
```

## 2. Luồng dữ liệu quan trọng đã kiểm chứng

1. **Identity & Email Verification Flow:** Bearer JWT → `verify_supabase_jwt()` gọi `/auth/v1/user` + `/rest/v1/user_roles` → tạo `UserProfile(id, email, email_verified, roles)`. Endpoint không tin `user_id`/`email` từ JSON body.
2. **Activation Flow:** Admin cấp mã (`POST /api/v1/admin/orders/{order_code}/issue-activation-code`) → lưu `SHA-256` hash (`code_hash`) + `code_hint` → Student nhập mã (`POST /api/v1/student/activation/unlock`) → giao dịch atomic (`FOR UPDATE` RPC hoặc SQLite `BEGIN IMMEDIATE`) → mở khóa theo `course_id` → lọc `open_classes` (`_filter_eligible_open_classes`).
3. **Gateway Parity:** Frontend `apiRequest()` trong `frontend/src/lib/api-client.ts` tự động đính kèm Supabase Bearer token và gọi `/api/v1/*` qua Next.js gateway.
