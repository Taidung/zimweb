<#
.SYNOPSIS
    Zero-Cost Fast Preflight Gate for ZIM WEB Vibe Engineering.
.DESCRIPTION
    Runs fast deterministic checks (< 25s) before committing or running full cloud E2E:
    1. Frontend TypeScript typecheck + Vitest unit suite
    2. Backend fast deterministic pytest suite (zero external LLM calls)
    3. Gitleaks secret scan
#>

$ErrorActionPreference = "Stop"
$sw = [System.Diagnostics.Stopwatch]::StartNew()
$repoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

Write-Host "=== ZIM WEB Zero-Cost Fast Preflight ===" -ForegroundColor Cyan

Push-Location (Join-Path $repoRoot "frontend")
try {
    Write-Host "[1/3] Frontend: npm run typecheck && npm test" -ForegroundColor Yellow
    npm run typecheck
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    npm test
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}

Push-Location $repoRoot
try {
    Write-Host "[2/3] Backend Fast Deterministic Suite: pytest (guard + educational intelligence)" -ForegroundColor Yellow
    pytest tests/test_zero_cost_guard.py tests/test_mission_09_educational_intelligence.py -q
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host "[3/3] Security: gitleaks git --redact --no-banner" -ForegroundColor Yellow
    gitleaks git --redact --no-banner
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}

$sw.Stop()
Write-Host ("PASS: Fast Preflight completed in {0:N2}s" -f $sw.Elapsed.TotalSeconds) -ForegroundColor Green
