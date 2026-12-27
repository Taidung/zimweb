# ZIM WEB — ENGINEERING TOOLCHAIN REFERENCE

**Last Updated:** 2026-11-25  
**Target Environment:** Windows 11 / PowerShell / Next.js 15+ / Python 3.13 FastAPI / Supabase Cloud / Vercel

---

## 1. INSTALLED & VERIFIED TOOLCHAIN

| Tool | Official Repository | Verified Version | Scope | Verification Command | Purpose & Project Integration |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Git** | https://github.com/git/git | `2.56.0.windows.4` | System | `git --version` | Version control, branching, commit history |
| **GitHub CLI (`gh`)** | https://github.com/cli/cli | `2.105.0` | System (`winget`) | `gh --version` | PRs, issues, releases, GitHub Actions inspection (`gh auth login` required) |
| **Node.js / npm** | https://github.com/nodejs/node | `v20.20.2` / `10.8.2` | User (`nvm4w`) | `node --version` | Frontend runtime & package management (`frontend/package.json`) |
| **Vercel CLI** | https://github.com/vercel/vercel | `66.6.0` | Global (`npm -g`) | `vercel --version` | Preview deployment (`vercel deploy ./frontend`), log & status inspection (linked in `frontend/.vercel/project.json`) |
| **Supabase CLI** | https://github.com/supabase/cli | `3.4.0` | Global (`npm -g`) | `supabase --version` | Migration validation, schema diff, type generation (`supabase login` required for remote CLI) |
| **Playwright (`@playwright/test`)** | https://github.com/microsoft/playwright | `1.65.1` | Project (`frontend/devDependencies`) | `npx playwright --version` | Real browser E2E (`frontend/playwright.config.ts`, `frontend/e2e/smoke.spec.ts`, `npm run test:e2e`) |
| **Lighthouse CI (`@lhci/cli`)** | https://github.com/GoogleChrome/lighthouse-ci | `0.15.1` | Project (`frontend/devDependencies`) | `npx lhci --version` | Performance, Accessibility, SEO, Best Practices audit (`npm run audit:lhci`) |
| **Python** | https://github.com/python/cpython | `3.13.2` | User | `python --version` | FastAPI backend & `pytest` test suite |
| **uv** | https://github.com/astral-sh/uv | `0.13.9` | User (`winget`) | `uv --version` | Fast reproducible Python environment & dependency management |
| **Ruff** | https://github.com/astral-sh/ruff | `0.17.6` | User (`winget`) | `ruff --version` | Python linting & formatting (`npm run lint:backend`) |
| **Gitleaks** | https://github.com/gitleaks/gitleaks | `8.30.1` | User (`winget`) | `gitleaks version` | Secret scanning across Git history & tracked files (`npm run security:gitleaks`) |
| **Trivy** | https://github.com/aquasecurity/trivy | `0.76.2` | User (`winget`) | `trivy --version` | Dependency (`package-lock.json`, `requirements.txt`) & `Dockerfile` config scanning |

### Conditionally Blocked / Not Required Tools
- **Semgrep (`https://github.com/semgrep/semgrep`):** `BLOCKED` on native Windows (Semgrep CLI does not support native Windows execution without WSL2 or Docker). Use WSL2 or Docker when running Semgrep SAST scans.
- **Docker Desktop:** `BLOCKED` (not installed; requires Administrator privileges and system reboot). `Dockerfile` and `docker-compose.yml` are validated statically via `trivy config`.
- **pnpm:** `NOT_REQUIRED` (project standardizes on `npm` with `frontend/package-lock.json`).

---

## 2. USAGE EXAMPLES

```powershell
# Verify full toolchain non-destructively
powershell -ExecutionPolicy Bypass -File .\scripts\verify-toolchain.ps1

# Frontend checks (from frontend/)
npm run typecheck
npm test
npm run lint
npm run build
$env:PLAYWRIGHT_BASE_URL="https://your-preview.vercel.app"; npm run test:e2e

# Backend lint & tests (from frontend/ or repo root)
ruff check services/ai_knowledge --statistics
$env:PYTHONPATH="."; python -m pytest tests/ -q

# Security scans (never omit --redact on Gitleaks)
gitleaks git --redact --no-banner
trivy config --quiet Dockerfile
trivy fs --cache-dir "D:\.trivy-cache" --scanners vuln --severity CRITICAL,HIGH --quiet frontend/package-lock.json
```

---

## 3. SECURITY & UPDATE STRATEGY

- **Never expose secrets:** Always pass `--redact` when running `gitleaks`. Never commit `.env`, `.env.local`, or `.vercel` tokens (verified in `.gitignore`).
- **Trivy cache location on Windows:** Because `C:` has limited free space (<1 GB), always pass `--cache-dir "D:\.trivy-cache"` and set `$env:TEMP = "D:\.tmp"` when running `trivy fs`.
- **Remote safety:** Never run `supabase db reset`, unapproved `supabase db push --remote`, or `vercel --prod` without explicit Product Owner approval.
- **Updates:**
  - `winget upgrade GitHub.cli astral-sh.uv astral-sh.ruff Gitleaks.Gitleaks AquaSecurity.Trivy`
  - `npm update -g vercel supabase`
  - Project-local `@playwright/test` and `@lhci/cli` are pinned via `frontend/package.json` and `frontend/package-lock.json`.
