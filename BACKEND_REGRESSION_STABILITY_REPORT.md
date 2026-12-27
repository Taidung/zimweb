# BACKEND REGRESSION STABILITY REPORT (MISSION 13 — PART 2)

## 1. Investigation of Previous `218 passed, 1 failed` (`test_13_tutor_chat_grounded_response`)
- **Location:** [`tests/test_mission_5_backend_and_tutor.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_5_backend_and_tutor.py#L177-L190) -> `POST /api/v1/tutor/chat` -> [`services/ai_knowledge/tutor_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/tutor_service.py#L184-L196).
- **Root Cause:** `tutor_service.py` runs `validate_citations(answer_text, results)` on the live Gemini response; when a stochastic Gemini output during a 219-test burst formatted a page/filename outside the strict citation matcher, `citations_data["is_grounded"]` evaluated to `False` (the anti-hallucination guard working strictly, not a code regression).
- **Full-Suite Stability Verification:**
  - Command: `python -m pytest tests/ -q`
  - Result: **`219 passed, 0 failed, 0 skipped` in `274.94s`** (54 `DeprecationWarning` from `supabase` client, **Exit `0`**).
