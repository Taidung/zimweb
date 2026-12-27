# ZIM WEB — CLI & MCP INVENTORY (CLI_MCP_INVENTORY.md)

**Project:** ZIM WEB  
**Last Verified:** 2026-11-25 via `scripts/verify-toolchain.ps1` (Exit `0`) and live MCP calls  
**Budget:** **0 VND**

---

## 1. VERIFIED CLI TOOLS

| Tool | Version | Auth / Status | Primary Use | Cost |
| :--- | :--- | :--- | :--- | :---: |
| `git` | `2.56.0.windows.4` | Active (`main`) | Version control & diff audits | 0 VND |
| `gh` | `2.105.0` | Authenticated (`nguyenxuanquang230504-design`) | GitHub repo inspection | 0 VND |
| `vercel` | `66.6.0` | Authenticated (`nguyenxuanquang230504-2304`, `hobby`) | Preview deploy & `vercel inspect` (NO `--prod`) | 0 VND |
| `supabase` | `3.4.0` | Authenticated | Supabase CLI cross-check | 0 VND |
| `node` / `npm` | `v20.20.2` / `10.8.2` | Active | Frontend build, `tsc`, Vitest, Playwright, `lhci` | 0 VND |
| `python` / `uv` | `3.13.2` / `0.13.9` | Active | FastAPI runtime & `pytest` (`214/214`) | 0 VND |
| `ruff` | `0.17.6` | Active | Python linting | 0 VND |
| `gitleaks` | `8.30.1` | Active | Secret scanning (`0 leaks` across 16 commits) | 0 VND |
| `trivy` | `0.76.2` | Active | `Dockerfile` misconfig scan (`0` issues) | 0 VND |
| `@playwright/test` | `1.65.1` | Active | Browser E2E + `axe-core` WCAG 2A/2AA | 0 VND |
| `@lhci/cli` | `0.15.1` | Active | Lighthouse CI auditing | 0 VND |

## 2. MCP SERVERS & REJECTED / OPTIONAL TOOLS
- **`supabase_mcp` (`VERIFIED`):** 26 tools (`get_project`, `execute_sql`, `get_advisors`, `list_migrations`, `list_tables`, etc.) connected to `nyljdgkmmfuthfioyscx` (`ACTIVE_HEALTHY`, PG `17.12.0.000` GA).
- **Vercel MCP:** **Not installed** — replaced cleanly by **Vercel CLI `66.6.0`**.
- **Optional/Uninstalled:** `Docker`, `Semgrep` (`MISSING (OPTIONAL)` in `verify-toolchain.ps1`; not installed to avoid unnecessary bloat).
- **Rejected:** Any paid SaaS APM, paid LLM proxy, or paid CI runner (violates 0-VND policy).
