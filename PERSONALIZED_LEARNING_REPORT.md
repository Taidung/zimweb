# ZIM WEB — PERSONALIZED LEARNING ENGINE REPORT (MISSION 09)

**Project:** ZIM WEB  
**Date:** 2026-11-25  
**Module:** `services/ai_knowledge/recommendation_service.py`  
**Status:** **`VERIFIED`**

---

## 1. DATA SOURCES & PRIVACY BOUNDARIES
- **Inputs Used:** `student_learning_profiles` (`current_estimated_band`, `target_overall_band`, per-skill targets, `weekly_study_hours`), `LESSON_PROGRESS`, `COURSES`, and placement/assessment gaps.
- **Strict Tenant Isolation:** `generate_recommendations(user)` resolves `user_id` strictly from the authenticated `UserProfile` and never reads or exposes another student's profile.
- **ZIM-12 Separation:** Never overwrites teacher grades, teacher lesson plans, or teacher-controlled classroom records.

## 2. EXPLAINABLE RECOMMENDATION OUTPUTS
- **Skill Ranking:** Computes `skill_gaps = target_skill - current_estimated_band` across Writing, Speaking, Reading, and Listening to identify `priority_skill` (weakest/largest gap) and `strongest_skill` (smallest gap).
- **Traceable `data_evidence`:** Each `RecommendationItem` (`LESSON`, `PRACTICE`, `REVIEW_MISTAKE`) records `current_band`, `target_band`, `strongest_skill`, `skill_gap`, `weekly_study_hours`, and a concrete `next_milestone` (e.g., `+0.5 Band` within 4 weeks).
- **Zero Fabrication:** Never invents missing assessment scores; falls back transparently to documented baseline targets when optional per-skill records are absent.
