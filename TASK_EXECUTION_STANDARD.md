# ZIM WEB — TASK EXECUTION STANDARD (TASK_EXECUTION_STANDARD.md)

**Project:** ZIM WEB  
**Rule:** A task is NEVER marked `DONE` or `VERIFIED` merely because code was generated or compiled.

---

## MANDATORY 8-FIELD TASK TEMPLATE

Every task in `TASK_QUEUE.md` or mission plan must specify:
1. **User / Business Requirement:** Why the change is needed and which persona (`Guest`, `Student`, `Teacher`, `Admin`) benefits.
2. **Existing Behavior:** Verified current behavior from source code or live inspection.
3. **Expected Behavior:** Exact observable post-change behavior.
4. **Files Likely Affected:** Explicit file paths and owner role.
5. **Dependencies:** Upstream tasks, env vars, or PO approvals required.
6. **Test Cases:** Specific unit, integration, and/or browser cases (including negative/boundary cases).
7. **Acceptance Criteria:** Measurable pass/fail conditions (e.g., `HTTP 403`, `0 serious axe-core`, `used_llm=False` on fallback).
8. **Actual Verification Evidence:** Exact command, exit code, duration, passed/failed/skipped counts, and environment (`Local` vs `Preview URL`).

## FAILURE CLASSIFICATION STANDARD
Every test or command failure must be classified explicitly as one of:
- **Code regression** (introduced by current change → fix immediately)
- **Environment issue** (missing PATH/binary/port → fix or document)
- **External service / quota issue** (e.g., Gemini Free Tier `429 RESOURCE_EXHAUSTED` → handle gracefully, never fake `ANSWERED`)
- **Flaky test** (timing/hydration race → stabilize root cause, e.g., `waitUntil: "load"`)
- **Unverified behavior** (not yet executed → mark `NOT VERIFIED`)
