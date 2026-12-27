<#
.SYNOPSIS
    Non-destructive verification script for the ZIM WEB engineering toolchain.
.DESCRIPTION
    Checks availability, versions, and safe authentication status of required
    and optional CLI tools without modifying software or exposing secrets.
#>

$ErrorActionPreference = "Continue"

# Refresh PATH in current PowerShell session so newly installed tools are detected
$machinePath = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
$userPath = [System.Environment]::GetEnvironmentVariable("Path", "User")
if ($machinePath -or $userPath) {
    $env:Path = "$machinePath;$userPath"
}

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent $scriptDir
$frontendDir = Join-Path $repoRoot "frontend"

$requiredFailures = 0

function Test-CliTool {
    param(
        [string]$Name,
        [string]$Command,
        [string[]]$CommandArgs,
        [bool]$Required = $true,
        [string]$WorkingDir = $repoRoot
    )

    Push-Location $WorkingDir
    try {
        $exe = Get-Command $Command -ErrorAction SilentlyContinue
        if (-not $exe -and $Command -ne "npx") {
            $status = if ($Required) { "MISSING (REQUIRED)" } else { "MISSING (OPTIONAL)" }
            Write-Host ("[{0}] {1}" -f $status, $Name) -ForegroundColor $(if ($Required) { "Red" } else { "Yellow" })
            if ($Required) { $script:requiredFailures++ }
            return
        }

        $rawOutput = & $Command @CommandArgs 2>&1
        $exitCode = $LASTEXITCODE
        $output = $rawOutput | Where-Object { $_ -and $_.ToString().Trim() -ne "" } | Select-Object -First 1
        if ($exitCode -eq 0 -and $output) {
            Write-Host ("[OK] {0}: {1}" -f $Name, ($output.ToString().Trim())) -ForegroundColor Green
        } else {
            $status = if ($Required) { "ERROR (REQUIRED)" } else { "UNAVAILABLE (OPTIONAL)" }
            Write-Host ("[{0}] {1}" -f $status, $Name) -ForegroundColor $(if ($Required) { "Red" } else { "Yellow" })
            if ($Required) { $script:requiredFailures++ }
        }
    } catch {
        Write-Host ("[ERROR] {0}: {1}" -f $Name, $_.Exception.Message) -ForegroundColor Red
        if ($Required) { $script:requiredFailures++ }
    } finally {
        Pop-Location
    }
}

Write-Host "=== ZIM WEB Engineering Toolchain Verification ===" -ForegroundColor Cyan
Write-Host ("Windows: {0} | PowerShell: {1}" -f [System.Environment]::OSVersion.VersionString, $PSVersionTable.PSVersion.ToString())
Write-Host ""

Test-CliTool -Name "Git" -Command "git" -CommandArgs @("--version")
Test-CliTool -Name "GitHub CLI (gh)" -Command "gh" -CommandArgs @("--version")
Test-CliTool -Name "Node.js" -Command "node" -CommandArgs @("--version")
Test-CliTool -Name "npm" -Command "npm" -CommandArgs @("--version")
Test-CliTool -Name "Python" -Command "python" -CommandArgs @("--version")
Test-CliTool -Name "uv" -Command "uv" -CommandArgs @("--version")
Test-CliTool -Name "Ruff" -Command "ruff" -CommandArgs @("--version")
Test-CliTool -Name "Vercel CLI" -Command "vercel" -CommandArgs @("--version")
Test-CliTool -Name "Supabase CLI" -Command "supabase" -CommandArgs @("--version")
Test-CliTool -Name "Gitleaks" -Command "gitleaks" -CommandArgs @("version")
Test-CliTool -Name "Trivy" -Command "trivy" -CommandArgs @("--version")
Test-CliTool -Name "Playwright (@playwright/test)" -Command "npx" -CommandArgs @("playwright", "--version") -WorkingDir $frontendDir
Test-CliTool -Name "Lighthouse CI (@lhci/cli)" -Command "npx" -CommandArgs @("lhci", "--version") -WorkingDir $frontendDir
Test-CliTool -Name "Docker" -Command "docker" -CommandArgs @("--version") -Required $false
Test-CliTool -Name "Semgrep" -Command "semgrep" -CommandArgs @("--version") -Required $false

Write-Host ""
Write-Host "=== Authentication Status (Non-Secret) ===" -ForegroundColor Cyan

# GitHub CLI auth
$ghAuth = & gh auth status 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "[AUTH OK] gh: authenticated" -ForegroundColor Green
} else {
    Write-Host "[AUTH PENDING] gh: not authenticated (run 'gh auth login')" -ForegroundColor Yellow
}

# Vercel CLI auth
Push-Location $frontendDir
$vcWho = & vercel whoami 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host ("[AUTH OK] vercel: {0}" -f ($vcWho | Select-Object -First 1)) -ForegroundColor Green
} else {
    Write-Host "[AUTH PENDING] vercel: not authenticated (run 'vercel login')" -ForegroundColor Yellow
}
Pop-Location

# Supabase CLI auth
$sbProjects = & supabase projects list 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "[AUTH OK] supabase: authenticated" -ForegroundColor Green
} else {
    Write-Host "[AUTH PENDING] supabase CLI: not authenticated (run 'supabase login' or use Supabase MCP)" -ForegroundColor Yellow
}

Write-Host ""
if ($requiredFailures -gt 0) {
    Write-Host ("Toolchain verification finished with {0} missing/failing required tool(s)." -f $requiredFailures) -ForegroundColor Red
    exit 1
}

Write-Host "All required CLI tools are installed and verified." -ForegroundColor Green
exit 0
