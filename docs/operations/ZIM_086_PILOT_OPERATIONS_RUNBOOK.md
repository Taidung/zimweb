# ZIM-086 — CONTROLLED PILOT OPERATIONS RUNBOOK

**Project:** ZIM WEB  
**Last Updated:** 2026-11-25

---

## 1. ONBOARDING & CONSENT (GATED ON PO APPROVAL)
- **Students (5–10 proposed):** Require explicit written consent for pilot participation, microphone recording (`NOT_ASSESSED` if declined), and data retention terms before account activation.
- **Teachers (1–2 proposed):** Verify teacher role in `public.user_roles`, Zoom classroom link, and ZIM-12 separation rules (teacher grades/plans never overwritten by AI).

## 2. DAILY MONITORING CHECKLIST
1. Check `/healthz` and `/readyz` (confirm `database_connected: true`, `rag_ready: true`).
2. Inspect `router_telemetry` (`requested_backend`, `actual_backend`, `fallback_used`, `latency_ms`, `request_id`).
3. Review Admin **Đối Soát Thanh Toán QR**, **Xác Minh Email & SMTP**, and **Nhật Ký Kiểm Toán (`public.audit_logs`)**.
4. Review `ai_usage_logs` for token/cost anomalies.

## 3. INCIDENT RESPONSE, ROLLBACK & DATA RETENTION
- **P0 (Auth/RLS/Data/Payment):** Freeze affected operation, escalate to Product Owner + Engineering Lead, preserve `audit_logs`.
- **RAG Rollback:** Set `RAG_BACKEND=chroma` (instantaneous fallback; original `data/chroma` untouched).
- **Pilot Data Deletion:** At pilot end, export anonymized learning metrics and purge pilot test accounts only upon explicit Product Owner instruction.
- **Payment/Email Contingency:** While Live Bank API and Custom SMTP remain `BLOCKED`, use Admin manual QR reconciliation and manual account confirmation/support.
