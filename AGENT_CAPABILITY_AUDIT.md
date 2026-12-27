# AGENT CAPABILITY AUDIT & AUTONOMOUS OPERATING ENVIRONMENT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Agent:** Antigravity (Google DeepMind)  
**Host Environment:** Windows 11, PowerShell, Python 3.13.2  
**Date:** 2026-11-23  
**Status:** VERIFIED & COMPLETE (Phase A)  

---

## 1. EXECUTIVE SUMMARY

This audit establishes the formal technical capability baseline of the Antigravity agent in the ZIM WEB workspace. It identifies native customization mechanisms, execution boundaries, tool interfaces, persistent instruction protocols, and architectural constraints to enable autonomous, self-organizing engineering.

---

## 2. NATIVE PERSISTENT INSTRUCTION & CUSTOMIZATION SYSTEM

Antigravity features a built-in hierarchical discovery engine for project rules and skills:

### 2.1 Project Rules & System Instructions
- **Root-Level Instruction Files:** `AGENTS.md` and `GEMINI.md` located at repository root (`D:\quang_nguyen_ptit\zimwweb\AGENTS.md`).
- **Discovery Mechanism:** As files are accessed or turns initiated, Antigravity walks up from the active file/working directory to the repository root (where `.git` resides) and loads `AGENTS.md` and `GEMINI.md`.
- **Modular Rules Directory:** `.agent/rules/*.md` (or `.agents/rules/*.md`). Rules support frontmatter triggers (`always_on` or `model_decision`).
- **Precedence Hierarchy:**
  1. Workspace Project Customizations (Current working directory up to `.git` root).
  2. Declared configurations in `skills.json` / `plugins.json`.
  3. Global configuration (`~/.gemini/config/`).
  4. Built-in bundled skills.

### 2.2 Native Agent Skills Framework
- **Skill Location:** `.agent/skills/<skill-name>/SKILL.md` (or `.agents/skills/<skill-name>/SKILL.md`).
- **Format:** Standard markdown with YAML frontmatter containing `name` and `description`.
- **Loading Behavior:** **Progressive disclosure**. At turn start, only skill names and descriptions are injected into the agent context. Full procedure instructions and reference assets are loaded on-demand when the skill is activated.
- **Repository Check-in:** Fully trackable under Git, ensuring team-wide and cross-session persistence.

---

## 3. NATIVE EXECUTION PRIMITIVES & TOOL INVENTORY

Antigravity provides direct native tools operating without external JSON-RPC overhead:

| Tool Name | Scope & Purpose | Execution Characteristics |
| :--- | :--- | :--- |
| **`read_file`** | Reads text, code, JSON, markdown, and PDF files. | Max 800 lines or 46KB per call; supports line ranges and byte offsets. |
| **`write_file`** | Creates new files or appends to existing files. | Atomic file writes; parent directories created automatically. |
| **`edit_file`** | Precision drop-in search-and-replace. | Strict character-exact matching; fails if target string is ambiguous or mismatched. |
| **`run_command`** | Executes PowerShell commands in workspace. | Configurable synchronous wait (`WaitMsBeforeAsync`); long-running commands transition to background tasks. |
| **`manage_task`** | Process control for background tasks. | Actions: `list`, `status`, `send_input`, `kill`. Reactive wake-up on completion. |
| **`browser` subagent** | Built-in webview browser automation. | Full DOM interaction, form fills, button clicks, visual UI screenshots, file downloads/uploads. |
| **`run_workflow`** | Python workflow orchestration. | Executes multi-agent pipelines with `agent`, `parallel`, `pipeline`, and `phase`. |
| **`swarm`** | Swarm agent roster management. | Multi-agent collaboration board with shared message passing. |
| **`schedule`** | One-shot timers and recurring schedules. | Periodic triggers with jitter prevention. |
| **`search_web`** | Live Google search integration. | Factual research and external documentation queries. |

---

## 4. MCP INTEGRATION STATUS

- **Installed & Connected:** `supabase_mcp` (34 tools).
- **Target Project:** `nyljdgkmmfuthfioyscx` (`zimweb`, PostgreSQL 17.12 Cloud).
- **Tool Capabilities:** DDL/DML execution (`apply_migration`, `execute_sql`), schema reflection (`list_tables`, `list_migrations`), project settings (`get_publishable_keys`, `query_logs`), edge functions, and documentation search (`search_docs`).
- **Policy on Redundant MCPs:** As established in the MCP Ecosystem Audit, external filesystem, terminal, git, playwright, or context MCPs are **strictly prohibited** to prevent context window bloat, JSON-RPC latency, and attack surface expansion.

---

## 5. PERSISTENT MEMORY & SESSION RECOVERY ARCHITECTURE

Because LLM session contexts reset between invocations, Antigravity requires a **Repository-Backed Project Brain**:

```
                       ┌────────────────────────────────────────┐
                       │          Antigravity Session           │
                       └───────────────────┬────────────────────┘
                                           │
                        Reads on Startup   │   Updates on Handover
                                           ▼
       ┌───────────────────────────────────────────────────────────────────────┐
       │                       REPOSITORY-BACKED BRAIN                         │
       ├───────────────────────────────────┬───────────────────────────────────┤
       │ Root Operating Files:             │ Structured Docs Directory (docs/):│
       │  • AGENTS.md                      │  • docs/product/                  │
       │  • AUTONOMY_POLICY.md             │  • docs/business/                 │
       │  • PROJECT_STATE.md               │  • docs/architecture/             │
       │  • PROJECT_ROADMAP.md             │  • docs/database/                 │
       │  • TASK_QUEUE.md                  │  • docs/ai/                       │
       │  • DECISION_LOG.md                │  • docs/security/                 │
       │  • KNOWN_ISSUES.md                │  • docs/engineering/              │
       │  • WORKLOG.md                     │  • docs/testing/                  │
       └───────────────────────────────────┴───────────────────────────────────┘
```

### Protocol for Session Handover:
1. Every new turn begins with the **Startup Ingestion Sequence** (reading `AGENTS.md`, `PROJECT_STATE.md`, `TASK_QUEUE.md`).
2. Every session termination ends with the **Checkpoint Handover Sequence** (recording Git SHA, exact files modified, test evidence, task queue status, and next recommended task).

---

## 6. SUPPORTED VS. UNSUPPORTED CAPABILITIES

### Supported:
- Autonomous local code inspection, file writing, surgical editing.
- Local pytest and node test suite execution.
- Read-only and authorized DDL cloud database execution via `supabase_mcp`.
- Multi-agent delegation and browser automation.
- Repository-backed persistent knowledge retention across sessions.
- Self-testing and regression analysis.

### Unsupported (Physical Boundaries):
- Model weight modification (Agent cannot update neural weights; knowledge is stored in repo markdown/code).
- Background execution when the host OS / Antigravity client is powered off.
- Access to external private chat histories (e.g. ChatGPT web chats) not committed to the repository.
- Autonomous execution of destructive cloud actions without explicit owner authorization.

---

## 7. CONCLUSION

The Antigravity operating environment provides all necessary native primitives (`AGENTS.md`, `.agent/skills/`, `run_command`, `supabase_mcp`) to sustain a fully autonomous engineering lifecycle.

Proceeding to **Phase B: Build the Project Brain**.
