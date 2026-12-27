# MISSION 1 IMPLEMENTATION PLAN — PROJECT BASELINE & GIT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Mission:** 1 — Project Baseline & Git  
**Author:** Lead Software & DevOps Engineer (Antigravity)  
**Supervisor:** ChatGPT / Project Owner  
**Date:** 2026-11-22  
**Status:** DRAFT / IN EXECUTION  

---

## 1. MISSION OBJECTIVE & SCOPE

The objective of Mission 1 is to establish a secure, version-controlled, fully documented, and backed-up engineering baseline for the ZIM WEB platform without altering or degrading any existing assets.

### Key Deliverables
1. **Workspace Inspection & Dependency Audit:** Full audit of existing modules, configuration files, and assets.
2. **Git Repository Initialization:** Establish an independent, dedicated Git repository for `zimwweb` with bulletproof secret exclusions.
3. **Data Integrity & Backup:** Create an isolated, verifiable backup of the 6 original IELTS PDFs, ChromaDB database, extraction metadata, migrations, and environment templates.
4. **Baseline Architecture Documentation:**
   - `docs/README.md` (Central Documentation Index)
   - `docs/architecture/PROJECT_BASELINE.md`
   - `docs/architecture/SYSTEM_ARCHITECTURE.md`
   - `docs/operations/BACKUP_AND_RECOVERY.md`
   - `docs/engineering/TECH_DEBT.md`
5. **Initial Baseline Commit:** Stage and commit verified non-secret source files to the local Git repository.
6. **Regression Verification:** Run existing unit/integration tests to ensure the baseline remains 100% stable.

---

## 2. CURRENT BASELINE ASSESSMENT

Based on the verified technical audit (`docs/audit/ZIM_WEB_CURRENT_STATE_AUDIT.md`):

| Component | Status | Verified Details |
|---|---|---|
| **Git Repository** | Untracked | `zimwweb` is currently an untracked directory inside parent repository `D:\quang_nguyen_ptit`. No commit history. |
| **Source PDFs** | 6 Files (15.6 MB) | 1,111 total pages. 5 clean; 1 (`ielts speaking master plan.pdf`) has corrupted `Identity-H` font extraction. |
| **Vector Store** | Incomplete | ChromaDB contains 909 vectors (3,072-dim) out of 1,061 extracted chunks. 152 chunks missing. |
| **Backend Service** | Functional (FastAPI) | `services/ai_knowledge/app.py` has 5 endpoints. Unit tests (7 pass, 1 skip). Live RAG currently blocked by Gemini 429 quota. |
| **Database** | Unapplied Migration | `supabase/migrations/202611220001_zim_learning_foundation.sql` (12 tables). No live connection (`NEXT_PUBLIC_SUPABASE_URL` unset). |
| **Frontend** | Mock Only | Disconnected static HTML prototypes in `.azure/.preview-temp/`. No Next.js application yet. |

---

## 3. STEP-BY-STEP EXECUTION PLAN

```mermaid
flowchart TD
    A["1. Deep Inventory & File Analysis"] --> B["2. Dedicated Git Repository Setup"]
    B --> C["3. Create Non-Destructive Backup Archive"]
    C --> D["4. Compute & Verify SHA-256 Hashes"]
    D --> E["5. Author Architecture Documentation Suite"]
    E --> F["6. Stage Verified Files & Create Baseline Commit"]
    F --> G["7. Execute Regression Tests"]
    G --> H["8. Gate 1 Evaluation & Report"]
```

### Step 1: Deep Inventory & File Analysis
- Re-verify all file paths, file sizes, and checksums.
- Identify sensitive files: `.env.local` contains active `GEMINI_API_KEY` and Supabase publishable key.
- Identify large/binary files: 6 PDFs (15.6 MB) and ChromaDB persistence SQLite/HNSW data (2.07 MB).

### Step 2: Dedicated Git Repository Strategy & Setup
- **Architectural Decision:** `zimwweb` must be an independent Git repository, decoupled from `D:\quang_nguyen_ptit` (personal academic repository).
- Initialize Git repository inside `D:\quang_nguyen_ptit\zimwweb`.
- Harden `.gitignore` to guarantee zero credential leakage:
  - Exclude `.env`, `.env.local`, `.env.*.local`
  - Exclude virtual environments (`.venv/`, `venv/`) and Python caches (`__pycache__/`, `*.pyc`)
  - Exclude local test logs, temporary execution scripts, and scratch directories
  - Exclude local backup directory (`backups/`)
  - Manage ChromaDB tracking: `data/chroma/` should be ignored from regular source commits, but backed up separately in backup archives.
- Verify exclusion with `git status` and `git check-ignore`.

### Step 3: Data Backup & Integrity Verification
- Create backup directory `backups/baseline_v1.0/` outside Git tracking.
- Copy:
  1. `IELTS 8.5/` (All 6 PDF source files)
  2. `data/chroma/` (Complete ChromaDB SQLite and HNSW index directory)
  3. `data/document_manifest.json` and `data/extraction_report.json`
  4. `supabase/migrations/`
  5. `.env.example`
- **Strict Rule:** DO NOT copy `.env.local` or secrets into the backup archive.
- Generate a cryptographic verification manifest `backups/baseline_v1.0/MANIFEST.sha256` containing SHA-256 hashes for all copied files.

### Step 4: Author Comprehensive Documentation Suite
Produce clean, standardized markdown documentation:
- `docs/README.md`: Central documentation index, navigation map, and mission statuses.
- `docs/architecture/PROJECT_BASELINE.md`: Exact physical file inventory, current capabilities, and verified limitations.
- `docs/architecture/SYSTEM_ARCHITECTURE.md`: Target architecture, domain models, role boundaries, and component interaction diagrams.
- `docs/operations/BACKUP_AND_RECOVERY.md`: Backup protocol, restoration runbooks, and disaster recovery procedures.
- `docs/engineering/TECH_DEBT.md`: Detailed P0–P3 technical debt register with remediation plans.

### Step 5: Review Staged Files & Create Initial Baseline Commit
- Review `git status` in `zimwweb`.
- Confirm zero secrets or untracked sensitive data in staging.
- Create initial Git commit: `feat(baseline): initialize ZIM WEB engineering baseline and core assets`.

### Step 6: Regression Testing
- Execute `services/ai_knowledge/test_knowledge_service.py`.
- Verify that ChromaDB reads, PDF discovery, and deterministic hashing functions operate identically to pre-baseline state.

### Step 7: Gate 1 Review & Report
- Prepare Mission 1 Completion Report in the standardized Section 14 format.
- Submit to project owner for approval before advancing to Mission 2.

---

## 4. RISK ASSESSMENT & MITIGATIONS

| Risk | Severity | Mitigation Strategy |
|---|---|---|
| Accidental Git commit of `.env.local` containing `GEMINI_API_KEY` | **CRITICAL** | Strict `.gitignore` validation; run `git status` and file-by-file inspection prior to staging. |
| Conflict between parent repo (`D:\quang_nguyen_ptit`) and new repo (`zimwweb`) | **MEDIUM** | Parent repo sees `zimwweb` as an independent nested repository / submodule; ignore `zimwweb/` in parent repo if needed. |
| Corruption or loss of existing 909 ChromaDB vectors | **HIGH** | Perform a non-destructive file copy of `data/chroma/` into `backups/baseline_v1.0/` before any Git or file actions. |
| Data loss in original 6 IELTS PDFs | **HIGH** | Full backup to `backups/baseline_v1.0/IELTS 8.5/` with SHA-256 integrity cross-check. |

---

## 5. GATE 1 ACCEPTANCE CRITERIA

- [ ] Dedicated Git repository initialized in `zimwweb`.
- [ ] `.gitignore` hardened and verified to block all secrets and large caches.
- [ ] Cryptographically verified backup created at `backups/baseline_v1.0/`.
- [ ] Documentation suite (`PROJECT_BASELINE.md`, `SYSTEM_ARCHITECTURE.md`, `BACKUP_AND_RECOVERY.md`, `TECH_DEBT.md`, `docs/README.md`) authored and verified.
- [ ] Initial Git baseline commit created without secrets.
- [ ] Baseline test suite passes with zero regressions.
- [ ] Mission 1 Report submitted to Project Owner.
