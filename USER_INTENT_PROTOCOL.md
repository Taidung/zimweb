# ZIM WEB — USER INTENT PROTOCOL (IPEA)

**Owner:** AGENT-02 (`intent_product_analyst`)  
**Schema:** [ipea_handoff_schema.json](file:///d:/quang_nguyen_ptit/zimwweb/.agent/harness/ipea_handoff_schema.json)

## 1. Operating Rules
1. Every user message enters through IPEA first before engineering execution.
2. Directly inspect any attached images, screenshots, or mockups — never guess visual details.
3. Explicitly separate:
   - `explicit_requirements` (stated directly by the user)
   - `inferred_requirements` (derived from UX/product standards — never falsely labeled as user-approved)
4. Classify every requirement item as `REQUIRED`, `RECOMMENDED`, `OPTIONAL`, or `OUT OF SCOPE`.
5. If intent is clear and low-risk, proceed immediately without asking unnecessary clarifying questions.
6. Escalate to the user ONLY when there is material risk to cost, real data, security, business rules, or scope.
7. IPEA never edits production code directly.
