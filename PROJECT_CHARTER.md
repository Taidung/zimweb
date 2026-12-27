# ZIM WEB — PROJECT CHARTER

**Project Name:** ZIM WEB (IELTS AI Knowledge & Personalized Learning Platform)  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Date Established:** November 2026  
**Status:** ACTIVE ENGINEERING  

---

## 1. VISION & PURPOSE

ZIM WEB is an advanced, AI-personalized English learning platform engineered specifically for IELTS candidates (Listening, Reading, Writing, Speaking) with integrated Vocabulary and Grammar learning systems.

The core differentiator of ZIM WEB is **deterministic knowledge grounding**:
Unlike generic conversational AI tutors that hallucinate grammar rules or invent scoring guidelines, ZIM WEB anchors every evaluation, answer, and curriculum recommendation in verified IELTS masterclass pedagogical resources through a hybrid Retrieval-Augmented Generation (RAG) architecture.

---

## 2. PROJECT STAKEHOLDERS & GOVERNANCE

| Role | Entity | Responsibilities & Authority |
| :--- | :--- | :--- |
| **Project Owner** | User | Final business decisions, approval of migrations, deployment authorization, and financial/cloud spending control. |
| **System Architect** | ChatGPT | High-level system design, architectural oversight, mission scoping, and security policy authoring. |
| **Engineering Agent** | Antigravity | Autonomous technical execution, repository baseline audits, backend development, database engineering, RAG tuning, and verification. |

---

## 3. SCOPE OF WORK

### 3.1 In-Scope Capabilities
1. **IELTS Knowledge Base & RAG:** Ingestion, deterministic chunking, and dual-space vector search across 6 IELTS source reference books (Listening, Reading, Writing, Speaking).
2. **PostgreSQL Relational Schema & Storage:** Supabase Cloud infrastructure supporting multi-tenant RBAC (Student, Teacher, Admin), 41 relational tables, strict RLS, and 4 private/public storage buckets.
3. **Backend API Platform:** High-performance FastAPI REST API supporting curriculum discovery, student lesson progress, classroom cohorts, assignments, submissions, and teacher feedback.
4. **Specialized IELTS AI Tutor:** Multi-turn conversational tutor, 4-criterion Writing evaluation (TR, CC, LR, GRA), 3-criterion Speaking evaluation (FC, LR, GRA; Pronunciation marked `NOT_ASSESSED` pending audio pipeline), and distractor-analyzing Question Explainer.
5. **Modern Frontend Web App:** Next.js (TypeScript, Tailwind CSS, shadcn/ui) delivering intuitive learning interfaces, interactive audio/recording widgets, and teacher grading dashboards (Planned Mission 6).

### 3.2 Out-of-Scope (Current Phase)
- Official IELTS testing or certificate issuance.
- Native mobile applications (iOS/Android) — web-first responsive design is prioritized.
- Real-time video conferencing for classrooms.

---

## 4. KEY SUCCESS METRICS

1. **Retrieval Groundedness:** >95% retrieval accuracy with zero hallucinated source citations.
2. **Security & Isolation:** 100% of database tables enforced with Row Level Security; 0 cross-student data exposure.
3. **Latency Standards:** Vector search < 250ms; AI tutor response generation < 3.5s.
4. **Reliability:** 100% test pass rate across regression and integration test suites.

---

## 5. REVISION & AMENDMENT POLICY

Amendments to this charter require explicit approval by the Project Owner.
