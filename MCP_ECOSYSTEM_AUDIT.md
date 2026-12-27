# MCP ECOSYSTEM AUDIT & INFRASTRUCTURE ARCHITECTURE REPORT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Role:** Senior AI Engineering Infrastructure Architect  
**Date:** 2026-11-23  
**Status:** COMPLETE — AWAITING OWNER REVIEW & APPROVAL  
**Baseline Git HEAD:** `10867fe5341bfd716336d51a6f0abc28d46937fa`  
**Active Supabase Project ID:** `nyljdgkmmfuthfioyscx`

---

## 1. EXECUTIVE SUMMARY

An independent technical audit of the Model Context Protocol (MCP) ecosystem and native Antigravity capabilities was conducted for the ZIM WEB project.

### Core Audit Findings:
1. **Existing MCP Inventory:** Exactly **one (1)** external MCP server is currently configured and active: `supabase_mcp`. It exposes 34 database, platform, migration, and storage operations against Supabase project `nyljdgkmmfuthfioyscx`.
2. **Native Tooling Overlap:** Antigravity provides robust native built-in tools for filesystem operations (`read_file`, `write_file`, `edit_file`), local terminal execution (`run_command`), background process monitoring (`manage_task`), and interactive web automation (`browser` subagent). Installing filesystem, terminal, or generic browser MCPs would introduce **redundancy, context bloat, and security surface expansion**.
3. **Project Technology Stack Audit:**
   - **FastAPI:** **ACTIVELY USED** (`fastapi==0.115.12`, `services/ai_knowledge/app.py`).
   - **Supabase:** **ACTIVELY USED** (`supabase==2.34.1`, PostgreSQL 17 Cloud, `supabase/migrations/`, `supabase_mcp`).
   - **Gemini API:** **ACTIVELY USED** (`google-genai==2.18.0`, `gemini-2.5-flash`, `gemini-embedding-001`, `gemini-embedding-2`).
   - **ChromaDB:** **ACTIVELY USED** (`chromadb==1.5.9`, `data/chromadb_v1`, `data/chromadb_v2`).
   - **Next.js:** **NOT YET IMPLEMENTED** (no `package.json`, no Next.js files; planned for Mission 6 frontend).
4. **Candidate MCP Evaluations:**
   - **Playwright MCP:** **REJECTED (DUPLICATE)**. Fully covered by native `browser` subagent and local headless test runners.
   - **Context7 MCP:** **REJECTED (DUPLICATE/INCOMPATIBLE)**. ZIM WEB has a dedicated custom IELTS RAG engine and ChromaDB vector store.
   - **GitHub MCP:** **DEFERRED (OPTIONAL)**. Local Git CLI via `run_command` handles 100% of current version control needs without exposing remote tokens.
   - **Vercel MCP:** **DEFERRED**. Irrelevant until the Next.js frontend is implemented and ready for cloud deployment.
   - **Sentry MCP:** **DEFERRED**. Irrelevant until production deployment and telemetry monitoring are initiated.
5. **Architectural Recommendation:** **Maintain the Lean Single-MCP Baseline (`supabase_mcp` only)**. Do not install additional MCP servers at this stage.

---

## 2. EXISTING MCP INVENTORY

The Antigravity runtime environment currently mounts a single external MCP server:

### `supabase_mcp`
- **Location:** `C:\Users\quang\.gemini\antigravity\mcp\supabase_mcp`
- **Target Project:** `nyljdgkmmfuthfioyscx` (`zimweb`, Singapore `ap-southeast-1`)
- **Connection Mode:** Lazily loaded JSON-RPC protocol
- **Tool Inventory (34 tools):**
  | Capability Domain | Registered MCP Tools |
  | :--- | :--- |
  | **Database DDL / DML** | `apply_migration`, `execute_sql`, `list_tables`, `list_migrations`, `list_extensions` |
  | **Project Management** | `get_project`, `list_projects`, `create_project`, `pause_project`, `restore_project`, `get_project_url`, `get_publishable_keys`, `get_advisors` |
  | **Organization & Logs** | `list_organizations`, `get_organization`, `query_logs` |
  | **Branching & CI** | `create_branch`, `list_branches`, `delete_branch`, `merge_branch`, `reset_branch`, `rebase_branch` |
  | **Compute & Functions** | `list_edge_functions`, `get_edge_function`, `deploy_edge_function`, `create_edge_function_secret` |
  | **Analysis & Notebooks**| `create_notebook`, `list_notebooks`, `get_notebook`, `run_notebook`, `delete_notebook`, `submit_feedback`, `delete_feedback` |
  | **Documentation** | `search_docs` |
  | **Code Generation** | `generate_typescript_types` |

- **Operational Role in ZIM WEB:** Critical for remote schema migrations, RLS verification, PostgreSQL catalog inspection, and PostgREST metadata synchronization.

---

## 3. NATIVE ANTIGRAVITY TOOL INVENTORY

Antigravity features built-in native execution primitives that execute directly in the environment without external MCP middleware:

| Category | Native Capability | Tool Name / Invocation | Description & Scope |
| :--- | :--- | :--- | :--- |
| **Filesystem** | File Read | `read_file` | Read text, binary, markdown, code, and PDFs (up to 800 lines/46KB per call). |
| **Filesystem** | File Create/Append | `write_file` | Create or append files in workspace or artifact directories. |
| **Filesystem** | Surgical Edit | `edit_file` | Exact drop-in search-and-replace for file modification. |
| **Terminal / CLI** | Shell Execution | `run_command` | Execute PowerShell commands, run tests, manage processes, background daemons. |
| **Process Control**| Task Management | `manage_task` | List, inspect logs, deliver input, or terminate background processes. |
| **Version Control**| Git Operations | `run_command` (`git ...`) | Direct execution of native Git CLI (`git add`, `git commit`, `git diff`, `git log`, `git checkout`). |
| **Browser** | Webview Automation | `invoke_subagent(TypeName="browser")` | Full visual browser automation (DOM navigation, clicks, forms, screenshots, downloads, authenticated workflows). |
| **Intelligence** | Web Search | `search_web` | Live web querying via Google search engine. |
| **Ecosystem** | Marketplace | `search_marketplace` | Query Antigravity plugin and skill registries. |
| **Orchestration** | Multi-Agent / Workflow | `run_workflow`, `swarm`, `invoke_subagent` | Python DAG workflows and multi-agent coordination. |

---

## 4. PROJECT TECHNOLOGY STACK USAGE VERIFICATION

A comprehensive codebase audit was executed to verify the actual usage of key technologies:

```
D:\quang_nguyen_ptit\zimwweb
├── data/
│   ├── chromadb_v1/             <-- [VERIFIED: ChromaDB v1 vector store (909 records)]
│   └── chromadb_v2/             <-- [VERIFIED: ChromaDB v2 vector store (981 clean records)]
├── services/
│   └── ai_knowledge/
│       ├── app.py               <-- [VERIFIED: FastAPI application & API routers]
│       ├── auth_service.py      <-- [VERIFIED: Supabase Auth & JWT verification]
│       ├── knowledge_service.py <-- [VERIFIED: ChromaDB + Google GenAI embeddings & RAG]
│       ├── learning_service.py  <-- [VERIFIED: Student progress & skill assessment]
│       ├── models.py            <-- [VERIFIED: Pydantic schemas]
│       ├── recommendation_service.py
│       ├── tutor_service.py     <-- [VERIFIED: Gemini 2.5 Flash IELTS Tutoring engine]
│       └── requirements.txt     <-- [VERIFIED: Python dependencies]
├── supabase/
│   └── migrations/              <-- [VERIFIED: 3 PostgreSQL migrations for Supabase Cloud]
└── tests/                       <-- [VERIFIED: Pytest suites for FastAPI, Supabase, RAG]
```

### Detailed Usage Audit:

| Technology | Verified In Codebase? | Exact Implementation Details | Status |
| :--- | :---: | :--- | :--- |
| **FastAPI** | **YES** | `services/ai_knowledge/app.py`, `uvicorn==0.52.2`, `fastapi==0.115.12`. Defines REST endpoints for IELTS evaluation, knowledge query, learning goals, and tutor chat. | **Core Backend Service** |
| **Supabase** | **YES** | `services/ai_knowledge/auth_service.py` (`from supabase import create_client`), remote project `nyljdgkmmfuthfioyscx`, 41 PostgreSQL tables, RLS policies, 4 storage buckets. | **Primary Database & Auth** |
| **Gemini API** | **YES** | `services/ai_knowledge/knowledge_service.py`, `tutor_service.py` using `google-genai==2.18.0`. Uses `gemini-2.5-flash` for evaluation/chat and `gemini-embedding-001` / `gemini-embedding-2` for vectors. | **Core LLM & Embeddings** |
| **ChromaDB** | **YES** | `services/ai_knowledge/knowledge_service.py` using `chromadb==1.5.9`. Persistent storage in `data/chromadb_v1` and `data/chromadb_v2`. Stores 1,061 IELTS chunk vectors. | **Local Vector Store** |
| **Next.js** | **NO** | Environment variables prefixed `NEXT_PUBLIC_` exist in `.env.example`/`.env.local` in anticipation of Mission 6, but **no Next.js project, `package.json`, or React components exist** in the repository yet. | **Planned (Mission 6)** |

---

## 5. EVALUATION OF REQUESTED MCP CANDIDATES

| Candidate MCP | Purpose | Current Need Assessment | Verdict |
| :--- | :--- | :--- | :--- |
| **GitHub** | Repository, PR, issue & CI/CD management via GitHub API. | **Not needed at current phase.** All Git operations (`commit`, `branch`, `diff`, `status`, `log`) are executed faster, natively, and with zero credential exposure via `run_command` with the local Git CLI. | **DEFERRED (Optional)** |
| **Playwright** | Browser automation & headless end-to-end testing. | **Redundant & Duplicate.** Antigravity has the native `browser` subagent for live visual browser interaction. For headless automated test suites in CI/CD, running local `pytest-playwright` or `npx playwright` via `run_command` is superior and avoids MCP RPC overhead. | **REJECTED (Duplicate)** |
| **Context7** | External codebase vectorization, memory, & context management. | **Incompatible & Redundant.** ZIM WEB has a dedicated IELTS RAG architecture (ChromaDB + hybrid BM25 + Gemini embeddings + multi-tier retrieval routing). Introducing an external generic context MCP creates architectural confusion and conflicts with the existing grounded retrieval pipeline. | **REJECTED (Duplicate)** |
| **Vercel** | Vercel deployment, project settings, preview environments. | **Premature.** There is currently no frontend application in the workspace to deploy to Vercel. Next.js frontend development will be tackled in Mission 6. | **DEFERRED (Mission 6)** |
| **Sentry** | Production application error tracking & performance monitoring. | **Premature.** The system is currently in local development and testing. Error handling is managed via Python `logging` and FastAPI exception handlers. Sentry integration is appropriate only during cloud production staging. | **DEFERRED (Post-Launch)** |

---

## 6. DUPLICATE & REDUNDANT INTEGRATIONS TO AVOID

Installing MCP servers that duplicate native agent capabilities adds security risks, memory overhead, and context clutter. The following must **NOT** be installed:

1. **Filesystem MCP (`@modelcontextprotocol/server-filesystem`):**  
   *Reason:* Fully superseded by native `read_file`, `write_file`, and `edit_file`. External filesystem MCPs introduce path traversal and sandbox escape vulnerabilities.
2. **Terminal / Bash / Shell MCP:**  
   *Reason:* Fully superseded by native `run_command` (PowerShell) and `manage_task`.
3. **Puppeteer / Playwright MCP:**  
   *Reason:* Fully superseded by native `browser` subagent.
4. **Generic Vector / Memory MCP (Context7, Mem0, etc.):**  
   *Reason:* Conflicts with ZIM WEB’s custom ChromaDB v1/v2 RAG implementation and Supabase pgvector capabilities.
5. **Git MCP:**  
   *Reason:* Local Git CLI is already installed on the host and natively accessible via `run_command`.

---

## 7. SECURITY RISKS & THREAT MODELING

Adding external MCP servers expands the application's attack surface. The table below outlines key security risks:

```
       [Antigravity Agent]
               │
        ┌──────┴──────┐
        ▼             ▼
   [Native Tools]  [MCP Servers (JSON-RPC)]
   (Strict Core)      │
                      ├─► supabase_mcp (DB Superuser Risk)
                      ├─► GitHub MCP (Token Leakage Risk)
                      └─► Filesystem MCP (Path Traversal Risk)
```

| Threat Vector | Risk Description | Mitigating Architectural Control |
| :--- | :--- | :--- |
| **1. Credential Exposure & Token Leakage** | Storing GitHub PATs, Vercel API tokens, or Supabase service keys in MCP config files or process environments exposes them to accidental logging, git commits, or prompt extraction. | Rely on local OS authentication and native CLI tools (e.g. host `git credential-manager`). Never pass raw secret keys to MCP configs. |
| **2. Destructive Database Execution** | `supabase_mcp:execute_sql` runs with elevated privileges against the cloud PostgreSQL instance. Destructive DDL (`DROP`, `TRUNCATE`) could destroy user data. | Enforce pre-flight SQL audits, mandatory owner approval gates, and atomic transactions before executing any migration or DDL tool. |
| **3. Context Window Bloat & Hallucination** | Each installed MCP server injects all its tool schemas into the LLM context. Adding 5 unnecessary MCPs injects 50+ schemas, degrading model attention, increasing token costs, and causing tool selection errors. | Keep MCP count strictly minimal. Only install domain-specific servers that provide capabilities absent from native tools. |
| **4. Arbitrary Code & Sandbox Escape** | Third-party MCP servers running via `npx` or Docker may execute unvetted code, open unexpected ports, or establish outbound tunnels. | Prohibit auto-installing community MCP servers. Require explicit owner approval for any new server. |
| **5. Network Exfiltration (SSRF)** | Network-enabled MCP servers can be coerced via prompt injection into scanning internal subnets or exfiltrating `.env.local` values. | Strict adherence to credential redaction rules and no network-forwarding MCPs. |

---

## 8. FINAL RECOMMENDED MCP ARCHITECTURE

### Current Stage (Mission 4.2.1 / Mission 5: Backend API & AI Tutor)
- **Active MCP Servers (1):**
  - **`supabase_mcp`**: Retain for schema migrations, live catalog verification, and PostgREST debugging.
- **Native Antigravity Capabilities (Primary):**
  - Filesystem: `read_file`, `write_file`, `edit_file`
  - Shell / Automation: `run_command`
  - Version Control: Host `git` CLI via `run_command`
  - Browser Automation: Built-in `browser` subagent
- **Net External MCP Additions Needed:** **ZERO (0)**

### Staged Roadmap for Future Phases:
```
Current Stage (Mission 4-5)  ──►  Mission 6 (Frontend UI)       ──►  Production Staging
───────────────────────────       ───────────────────────────       ────────────────────────────
• supabase_mcp (Active)           • supabase_mcp                    • supabase_mcp
• Native Tools (Filesystem/CLI)   • Local Next.js dev server        • CI/CD via GitHub Actions
• ChromaDB / FastAPI / Gemini     • Local Playwright runner (CLI)   • Sentry SDK in code (No MCP)
                                  • Optional: Vercel CLI (or MCP)   • Cloudflare / Domain DNS
```

---

## 9. CONCLUSION & OWNER ACTION REQUIRED

The ZIM WEB infrastructure is lean, secure, and fully equipped with native Antigravity capabilities. No additional MCP servers should be installed at this time.

**No MCP configuration or environment files were modified during this audit.**

**Next Action:** Await project owner's review and approval of this audit before proceeding with Mission 4.2.1 completion and Mission 5.
