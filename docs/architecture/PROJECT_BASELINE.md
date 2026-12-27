# PROJECT BASELINE REPORT — ZIM WEB

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Date:** 2026-11-22  
**Baseline Author:** Lead Software & DevOps Engineer  
**Reference Document:** `docs/audit/ZIM_WEB_CURRENT_STATE_AUDIT.md`  

---

## 1. BASELINE SUMMARY

This document establishes the verified physical and logical baseline of the ZIM WEB repository prior to new engineering additions.

### High-Level Baseline Matrix

| Subsystem | Implemented Components | Verified State | Key Missing Elements |
|---|---|---|---|
| **Version Control** | Standalone Git repo on `main` branch | Clean, independent | Commit history (initialized in Mission 1) |
| **Frontend** | 6 static HTML files in `.azure/.preview-temp/` | Mock only | Next.js app, interactive state, API integration |
| **Backend API** | FastAPI service (`services/ai_knowledge/app.py`) | Functional | Authentication, rate limiting, logging, course/submission APIs |
| **RAG & Vector DB** | ChromaDB 1.5.9 (`data/chroma/chroma.sqlite3`) | 909 / 1,061 chunks stored | 152 missing chunks; garbled Speaking PDF text; query embedding blocked by Gemini 429 quota |
| **Primary DB** | SQL Migration (`supabase/migrations/`) | Unapplied | Live Supabase connection (`NEXT_PUBLIC_SUPABASE_URL` unset), course/class tables, teacher RLS access |
| **Source Documents**| 6 IELTS PDFs in `IELTS 8.5/` (15.6 MB) | 1,111 total pages | Font CMap translation / OCR for `ielts speaking master plan.pdf` |

---

## 2. PHYSICAL FILE INVENTORY & INTEGRITY

```
D:\quang_nguyen_ptit\zimwweb\
├── .azure/
│   ├── .preview-temp/ (8 files: giao-vien.html, hoc-vien.html, khoa-hoc.html, manifest.json, quan-tri.html, theme.css, thu-vien-pdf.html, trang-chu.html)
│   ├── project-plan.md (8.58 KB)
│   └── requirements.json (5.61 KB)
├── .github/agents/ (Azure scaffolding templates & shared references)
├── .vscode/settings.json
├── data/
│   ├── chroma/
│   │   ├── chroma.sqlite3 (22.38 MB - 909 vector records)
│   │   └── d4c615a2-d20e-49a3-9bc9-dc611844850a/ (HNSW index files)
│   ├── document_manifest.json (14.71 KB)
│   └── extraction_report.json (975.12 KB)
├── docs/
│   ├── README.md
│   ├── architecture/
│   │   ├── PROJECT_BASELINE.md
│   │   └── SYSTEM_ARCHITECTURE.md
│   ├── audit/
│   │   └── ZIM_WEB_CURRENT_STATE_AUDIT.md
│   ├── engineering/
│   │   └── TECH_DEBT.md
│   ├── missions/
│   │   └── MISSION_1_IMPLEMENTATION_PLAN.md
│   └── operations/
│       └── BACKUP_AND_RECOVERY.md
├── IELTS 8.5/
│   ├── ielts speaking master plan.pdf (691,420 bytes)
│   ├── IELTS Vocabulary Masterclass 8.5. Book 1. Roche Marc. 2018, 210p.pdf (4,559,868 bytes)
│   ├── IELTS_Collocations_Masterclass.pdf (1,522,452 bytes)
│   ├── IELTS_Grammar_Masterclass_8.5 (1).pdf (1,668,213 bytes)
│   ├── ielts_vocabulary_masterclass_85_book_ielts_listen.pdf (2,072,575 bytes)
│   └── IELTS_Writing_Masterclass_8_5.pdf (5,094,140 bytes)
├── services/ai_knowledge/
│   ├── app.py (2.79 KB)
│   ├── knowledge_service.py (25.10 KB)
│   ├── requirements.txt (129 bytes)
│   └── test_knowledge_service.py (4.54 KB)
├── supabase/migrations/
│   └── 202611220001_zim_learning_foundation.sql (10.23 KB)
├── .env.example (446 bytes)
├── .env.local (374 bytes - git-ignored)
└── .gitignore
```

---

## 3. SIX IELTS PDF AUDIT & PROVENANCE BASELINE

| Filename | SHA-256 Checksum | Size (Bytes) | Pages | Text Pages | Chunks Extracted | ChromaDB Vectors | Extraction Status |
|---|---|---|---|---|---|---|---|
| `ielts speaking master plan.pdf` | `a92fbb2f6e35acb92bfd1796027edd70024b09be3044ef328109a2250f7228fa` | 691,420 | 166 | 164 | 158 | 136 | **Defective:** `Identity-H` font encoding causes garbled glyphs (`,(/76 6SHDNLQJ`). |
| `IELTS Vocabulary Masterclass 8.5. Book 1. Roche Marc. 2018, 210p.pdf` | `ce1986f1988b1704b57a25c50da74e2073490adfcda438e057a1d5016b4a3f0a` | 4,559,868 | 211 | 207 | 206 | 180 | **Verified:** Clean English text. |
| `IELTS_Collocations_Masterclass.pdf` | `93fb56111b30a1328ba8ecf8fb5d9fa5cf01ec66b56fd1f9b78252dae49f8577` | 1,522,452 | 128 | 128 | 125 | 108 | **Verified:** Clean English text. |
| `IELTS_Grammar_Masterclass_8.5 (1).pdf` | `8fef7816bc7064b2e74dc1b1d85c42f25a7f2c63bbaf21b2b06ba275622e0c3a` | 1,668,213 | 171 | 163 | 157 | 126 | **Verified:** Clean English text. |
| `ielts_vocabulary_masterclass_85_book_ielts_listen.pdf` | `ef06ca54c5dd3c9e7c7ee0d85beff1af32ef5493316e09d42f45c128250e4825` | 2,072,575 | 191 | 189 | 184 | 162 | **Verified:** Clean English text. |
| `IELTS_Writing_Masterclass_8_5.pdf` | `53733ef5225704ef5e6108f8b6cd0c91999c1f06b2a2f7fed7cf0f2c605bf21d` | 5,094,140 | 244 | 244 | 231 | 197 | **Verified:** Clean English text. |
| **Total** | — | **15,608,668** | **1,111** | **1,095** | **1,061** | **909** | **85.7% Stored / 14.3% Missing** |

---

## 4. BASELINE TEST STATUS

Tests in `services/ai_knowledge/test_knowledge_service.py` executed:
- **Passed:** 7
- **Skipped:** 1 (`test_duplicate_ingestion_is_idempotent_when_key_is_present` — skipped due to 152 missing chunks and exhausted daily embedding quota)
- **Failed:** 0

---

## 5. BASELINE SECURITY & ENVIRONMENT POSTURE

- **`.env.local`:** Present, contains `GEMINI_API_KEY` (length 53) and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` (length 46).
- **Missing Env Keys:** `NEXT_PUBLIC_SUPABASE_URL` is missing.
- **Git Exposure:** Zero secrets have ever been committed to Git history.
- **`.gitignore` Rules:** `.env`, `.env.local`, `backups/`, `data/chroma/`, and python caches are strictly ignored.
