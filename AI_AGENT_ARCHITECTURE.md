# ZIM WEB — MULTI-AGENT SYSTEM ARCHITECTURE & GOVERNANCE
## AI Tutor · Teacher Assistant · Admin Scheduling Agent · AI Academic Advisor

**Project:** ZIM WEB  
**Version:** 2.0 (Mission ZIM-3R-12W)  
**Architecture Authority:** System Architect (ChatGPT) / Engineering Agent (Antigravity)  
**Operating Environment:** FastAPI Backend Core · Supabase Cloud · Google Gemini 2.5  
**Date:** 2026-11-23  

---

## 1. ARCHITECTURAL OVERVIEW

ZIM WEB implements a modular, evidence-grounded multi-agent system designed for an **AI + Teacher Hybrid Learning Model**. Rather than relying on unconstrained, monolithic LLM prompts, the platform orchestrates four specialized logical agents with bounded roles, explicit system instructions, structured input/output schemas, and strict human authorization gates.

```
+---------------------------------------------------------------------------------------------------+
|                                      ZIM WEB MULTI-AGENT ECOSYSTEM                                |
|                                                                                                   |
|   +--------------------------+     +--------------------------+     +-------------------------+   |
|   |      AI Tutor Agent      |     |  Teacher Assistant Agent |     | Admin Scheduling Agent  |   |
|   |                          |     |                          |     |                         |   |
|   | - 4-Skill Rubrics        |     | - 4-Week Progress Trend  |     | - Max 8-Student Cap     |   |
|   | - 6 ZIM Book Citations   |     | - Learning Stagnation    |     | - Timetable Conflicts   |   |
|   | - Prompt Injection Guard |     | - Draft Lesson Plans     |     | - Status: PROPOSED      |   |
|   | - Commercial Abstention  |     | - Status: PROPOSED       |     | - Human Approval Gate   |   |
|   +--------------------------+     +--------------------------+     +-------------------------+   |
|                ^                                 ^                               ^                |
|                |                                 |                               |                |
|   +-------------------------------------------------------------------------------------------+   |
|   |                                AI Academic Advisor Agent                                  |   |
|   |                                                                                           |   |
|   |  - Exam Countdown Pacing (e.g. 25-Day Countdown Urgency)                                  |   |
|   |  - Balanced Retention Rule: 65% Focused Weakness (W/S) + 35% Skill Retention (R/L)         |   |
|   |  - Educational Feasibility & Uncertainty Transparency                                     |   |
|   +-------------------------------------------------------------------------------------------+   |
+---------------------------------------------------------------------------------------------------+
```

---

## 2. THE FOUR SPECIALIZED AGENTS

### 2.1 AI Tutor Agent
- **Role:** Individualized 24/7 learning guide for IELTS Band 5.5–6.5 learners across Listening, Reading, Writing, and Speaking.
- **System Directives:**
  - Evaluates Writing submissions across official 4-criteria rubrics: Task Response (TR), Coherence & Cohesion (CC), Lexical Resource (LR), and Grammatical Range & Accuracy (GRA).
  - Evaluates Speaking with the Past-Present-Future (PPF) framework and explicitly flags automated pronunciation scores as non-official estimates.
  - Answers educational questions with page-level provenance citations from the 6 approved ZIM IELTS masterclass textbooks.
  - **Security Boundaries:** Rejects prompt injection attempts attempting to leak system prompts, database schemas, or secret placement test answer keys.
  - **Commercial Abstention:** Politely abstains from quoting tuition fees, promotional discounts, or band score guarantees, directing users to Academic Admissions.

### 2.2 Teacher Assistant Agent
- **Role:** Teaching companion synthesizing longitudinal student evidence to prepare teacher reports, identify students at risk, and draft lesson plans.
- **System Directives:**
  - Analyzes 4-week progression trends to identify learners in `IMPROVING`, `PLATEAU`, or `DECLINING` states.
  - Identifies irregular attendance, repeated grammatical errors, and students approaching exam dates.
  - Drafts lesson plans and homework recommendations grounded in class-wide weakness data.
  - **Human Authority Gate:** All lesson plans, homework tasks, and intervention proposals carry status `PROPOSED`. The agent cannot autonomously enact changes without explicit human instructor approval.

### 2.3 Admin Operations & Scheduling Agent
- **Role:** Operational coordinator analyzing enrollment demand, cohort capacity, and teacher workloads.
- **System Directives:**
  - Strictly enforces the **maximum 8-student capacity ceiling** per cohort.
  - Validates recurring timetables in `Asia/Ho_Chi_Minh` and detects teacher or student schedule conflicts.
  - Recommends class allocation, waitlist placement, or opening a new section when demand exceeds capacity.
  - **Human Approval Gate:** All recommendations are emitted as `PROPOSED`. The agent is strictly prohibited from autonomously publishing classes, altering rosters, or moving students without Admin authorization (`APPROVE`, `OVERRIDE`, `REJECT`).

### 2.4 AI Academic Advisor Agent
- **Role:** Strategic study planner calculating adaptive learning schedules based on the student's declared exam date and current proficiency.
- **System Directives:**
  - **Balanced Retention Rule:** When a student has high weakness in Writing/Speaking, allocates focused remedial time (65%) while strictly maintaining 35% practice in Reading/Listening to prevent score deterioration.
  - Computes remaining days until the exam and flags urgency (`STANDARD`, `HIGH`, `CRITICAL`).
  - Transparently explains allocation rationale and uncertainty factors without making unrealistic band guarantees.

---

## 3. STRUCTURED DATA CONTRACTS

Each agent emits structured Pydantic v2 execution results conforming to:

```python
class AgentExecutionResult(BaseModel):
    agent_name: str
    status: str  # SUCCESS, ABSTAINED, BLOCKED, PROPOSED
    evidence_citations: List[str]
    output_data: Dict[str, Any]
    rationale: str
    requires_human_approval: bool = False
    timestamp: str
```

---

## 4. AGENT SAFETY & RELIABILITY GOVERNANCE

1. **No Autonomous Roster/Grade Alteration:** Neither the AI Tutor nor the Teacher Assistant can alter official grades without human teacher review.
2. **Zero Hallucinated Citations:** All educational advice must reference approved ZIM PDF sources.
3. **No Certified Band Claims:** Internal practice estimates are explicitly labeled as provisional diagnostics.
4. **Idempotency & Auditing:** Every agent-suggested intervention or allocation review writes an immutable audit record in PostgreSQL.
