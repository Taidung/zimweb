# ZIM WEB — QUESTION BANK QUALITY AUDIT REPORT (MISSION 09)

**Project:** ZIM WEB  
**Date:** 2026-11-25  
**Source:** Live Supabase Cloud `public.question_bank` (`nyljdgkmmfuthfioyscx`) via `supabase_mcp:execute_sql`  
**Policy:** Read-only audit — zero production/approved records modified.  
**Status:** **`VERIFIED` (Provenance & Completeness)** / **`PARTIALLY VERIFIED` (Duplicate prompt cleanup deferred to PO)**

---

## 1. LIVE CATALOG AUDIT RESULTS (`public.question_bank`)

| Skill | Review Status | Total Rows | Active | Missing Explanation | Missing `source_pdf` | Missing `source_page` | Missing `answer_key` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `listening` | `APPROVED` | 8 | 8 | 0 | 0 | 0 | 0 |
| `reading` | `APPROVED` | 31 | 31 | 0 | 0 | 0 | 0 |
| `speaking` | `APPROVED` | 3 | 3 | 0 | 0 | 0 | 0 |
| `writing` | `APPROVED` | 3 | 3 | 0 | 0 | 0 | 0 |
| **Total** | **`APPROVED`** | **45** | **45** | **0** | **0** | **0** | **0** |

## 2. DUPLICATE & PROVENANCE CHECK
- **Unique `question_code`s:** `45 / 45` (100% unique codes).
- **Unique `prompt_text` hashes:** `23 / 45` (`22` rows share prompt text across seed variants/re-seeds).
- **Action Taken:** Preserved all `45` approved rows untouched per Mission 09 policy; flagged the 22 shared-prompt rows for optional PO-approved deduplication in a future curriculum curation pass.
