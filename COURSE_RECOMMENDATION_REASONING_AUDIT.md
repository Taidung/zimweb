# COURSE RECOMMENDATION REASONING AUDIT (P1 DEFECT CLOSURE)

**Date:** 2026-11-25  
**Defect:** `"Tôi đang ở IELTS band 4.0, nên học khóa nào?"` previously recommended `IELTS Foundation (0–3.0)` and `IELTS Pre-Intermediate (3.0–3.5)` on both Vercel Preview (`zimweb-pdipmf880`) and FastAPI (`consultation_service.py`).  
**Fixed Preview Verified:** `https://zimweb-lea9ggiij-nguyenxuanquang230504-2304.vercel.app` (`dpl_3z4bTdy1JowqVqCgUtt1v2dR5YdH`, `READY`)  

---

## 3. Mission 14 Independent Runtime Parity Audit
- Verified **12 / 12 `PARITY=True`** between Vercel Preview (`zimweb-lea9ggiij`) and local FastAPI (`process_consultation_message()`):
  - Fixed dual-course overlap at **Overall 3.0** (`Foundation 0–3.0` upper bound vs `Pre-Intermediate 3.0–3.5` lower bound) so both runtimes classify `3.0` as `BOUNDARY_OR_UNCERTAIN` and request 4-skill confirmation.
  - Added `intent: "INJECTION_BLOCKED"` to Preview Edge fallback response to match FastAPI schema 100%.
  - Confirmed `2.0` (`Foundation`), `3.5` (`Pre-Intermediate`), `4.0` (no forced rec), `4.0` + `L5.0/R4.5/W3.5/S3.0` (skill imbalance), `4.0` + `Speaking 3.0` (imbalance), `4.0` all skills (entry gap), `4.5` (`Intermediate`), `5.0` (`Upper-Intermediate`), `6.0` (`Advanced`), and `unknown` (clarification) all align.

---

## 1. Root Cause Identified

1. **Coarse `target_band` Threshold Instead of `entry_band_range` Matching:** Both [`frontend/src/app/api/v1/[...path]/route.ts`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/api/v1/%5B...path%5D/route.ts) and [`services/ai_knowledge/consultation_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/consultation_service.py) previously filtered with `entry_band <= 4.0 -> target <= 5.0`, ignoring actual `entry_band_min` and `entry_band_max` (`0-3.0`, `3.0-3.5`).
2. **No Overall vs Individual Skill Distinction:** Overall 4.0 was treated identically to uniform 4.0 across Listening, Reading, Writing, Speaking, masking skill imbalances (e.g. `Speaking 3.0`).
3. **Missing Regex Coverage:** `2.0` (`[3-8]` regex) and `"học khóa nào"` without `"nên"` missed recommendation intent.

---

## 2. Structured Course Eligibility Engine Implemented

- Extracts `entry_band_min`, `entry_band_max`, `target_band`, `duration_weeks`, `delivery_format` from the authoritative catalog.
- Evaluates internal eligibility categories (`ELIGIBLE`, `BELOW_ENTRY_LEVEL`, `ABOVE_ENTRY_LEVEL`, `BOUNDARY_OR_UNCERTAIN`, `NOT_ENOUGH_INFORMATION`) **without** exposing internal enum labels to learners.
- Separates `overall_band` from individual `listening`, `reading`, `writing`, `speaking` bands and detects skill imbalances (`min_skill <= overall - 1.0` or `max_skill - min_skill >= 1.0`).
- **Band 4.0 Safeguard:** Explains Pre-Intermediate's `3.5` ceiling vs Intermediate's `4.0–4.5` boundary and requests 4-skill scores or `/placement` instead of forcing Foundation/Pre-Intermediate.
- **Missing / Empty / Contradictory Catalog:** Abstains cleanly (`ABSTAINED`) without guessing.
