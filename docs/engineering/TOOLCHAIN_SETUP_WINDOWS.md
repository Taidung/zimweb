# ZIM WEB — WINDOWS TOOLCHAIN SETUP GUIDE

**Target OS:** Windows 11 + PowerShell 5.1+

## 1. Prerequisites
- Windows Package Manager (`winget`)
- Node.js `v20.x` via `nvm4w` (`node`, `npm`, `npx`)
- Python `3.13.x`
- Git for Windows

## 2. Install Global / User CLI Tools (Official Sources)

```powershell
# GitHub CLI, uv, Ruff, Gitleaks, Trivy via official winget manifests
winget install --id GitHub.cli -e --accept-source-agreements --accept-package-agreements
winget install --id astral-sh.uv -e --accept-source-agreements --accept-package-agreements
winget install --id astral-sh.ruff -e --accept-source-agreements --accept-package-agreements
winget install --id Gitleaks.Gitleaks -e --accept-source-agreements --accept-package-agreements
winget install --id AquaSecurity.Trivy -e --accept-source-agreements --accept-package-agreements

# Vercel & Supabase CLIs via official npm packages
npm install -g vercel supabase
```

Restart PowerShell (or refresh `$env:Path`) after `winget` installation.

## 3. Project-Local Frontend Tooling

```powershell
cd frontend
npm install
npx playwright install chromium
```

## 4. Authentication (Interactive — Never Store Tokens in Git)
- **Vercel CLI:** `vercel login` (already authenticated as `nguyenxuanquang230504-2304`)
- **GitHub CLI:** `gh auth login` (run interactively when PR/Issue automation is needed)
- **Supabase CLI:** `supabase login` (run interactively when remote CLI commands are needed; Supabase MCP is already available)

## 5. Disk Space Note for Trivy on This Machine
`C:` has limited free space, while `D:` has ample space. Run Trivy vulnerability scans with:

```powershell
$env:TEMP = "D:\.tmp"; $env:TMP = "D:\.tmp"
trivy fs --cache-dir "D:\.trivy-cache" --scanners vuln --severity CRITICAL,HIGH --quiet frontend/package-lock.json
```

## 6. Verification

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\verify-toolchain.ps1
```
