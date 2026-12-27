# 15 — EVIDENCE INDEX

| Artifact / Command / Subagent | Mô tả | Vị trí |
| :--- | :--- | :--- |
| **Independent Adversarial Review** | Review độc lập 6 Agents, Rule 3.7, Activation & RLS, `GAP-01`, `GAP-02` | Subagent `75d94890-9417-4a12-a4a0-9f29899aee3c` |
| **P0 Security Hardening Patch** | Vá `release_answer_key`, `assigned_class_ids`, `has_audio`, `email_verified` fallback | [`services/ai_knowledge/app.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/app.py) |
| **Durable Activation Service** | Single-authoritative `supabase` / `sqlite` service với SHA-256 & atomic redemption | [`services/ai_knowledge/activation_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/activation_service.py) |
| **Supabase Activation Migration** | Additive DDL + deny-by-default RLS + `redeem_student_activation_code` RPC | [`supabase/migrations/202612010001_student_activation_codes.sql`](file:///D:/quang_nguyen_ptit/zimwweb/supabase/migrations/202612010001_student_activation_codes.sql) |
| **Mission 12 Security Tests** | 3 tests chặn guest answer key, teacher cohort spoof, unverified contact_email | [`tests/test_mission_12_security_hardening.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_12_security_hardening.py) |
| **Activation Flow Tests** | 12 tests local SQLite, concurrency 6 luồng, restart, course A/B, `open_classes` | [`tests/test_student_activation_flow.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_student_activation_flow.py) |
| **Cloud Adapter & JWT Tests** | 3 tests Supabase mode RPC & `/auth/v1/user` `email_verified` / anti-spoof | [`tests/test_activation_cloud_and_jwt.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_activation_cloud_and_jwt.py) |
| **Frontend Gate Component** | `apiRequest()` JWT + error/retry + `/courses` & `/placement` links | [`frontend/src/components/StudentActivationGate.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/components/StudentActivationGate.tsx) |
| **Mission 11 & 11.1 Reports** | Báo cáo chi tiết hardening & cloud durability | [`15_ACTIVATION_FLOW_HARDENING.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/missions/mission-11/15_ACTIVATION_FLOW_HARDENING.md), [`16_ACTIVATION_CLOUD_DURABILITY_AND_E2E.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/missions/mission-11/16_ACTIVATION_CLOUD_DURABILITY_AND_E2E.md) |
