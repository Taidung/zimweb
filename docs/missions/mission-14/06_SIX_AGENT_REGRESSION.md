# 06 — SIX AGENT REGRESSION

- Sáu Product AI Agents (`admission_agent`, `ielts_tutor_agent`, `learning_coach_agent`, `teacher_assistant_agent`, `assessment_agent`, `admin_assistant_agent`) giữ nguyên 6 mission, `AGENT_ROLE_MATRIX`, và 30 skills tách biệt.
- Toàn bộ kiểm thử `GAP-05`, `GAP-02` fail-closed, `test_mission_12_security_hardening.py` (3/3), `test_mission_13_blocker_closure.py` (5/5), `test_mission_13_1_verification.py` (3/3), và `test_mission_122_ai_learning_quality.py` đều **PASS** trong batch `365` non-live tests.
- **Lưu ý trung thực:** `test_mission_112_multi_agent_platform.py` có 2 assertions liên quan đến chuỗi `"NOT_ASSESSED"` trong `PLACEMENT_TEST` của `assessment_agent` đang fail ở thay đổi sẵn có trước Mission 11 (đã ghi rõ ở `04_FULL_NON_LIVE_REGRESSION.md`).
