param(
    [switch]$SkipDocker,
    [switch]$SkipNpm,
    [switch]$SkipPython
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root

function Invoke-CheckedCommand {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Command
    )

    Invoke-Expression $Command
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code ${LASTEXITCODE}: $Command"
    }
}

Write-Host "[1/5] Checking prerequisites..."
$required = @("node", "npm", "python", "docker")
foreach ($cmd in $required) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
        throw "Missing required command: $cmd"
    }
}

if (-not $SkipDocker) {
    Write-Host "[2/5] Starting Docker services (Postgres + Redis)..."
    Invoke-CheckedCommand "docker compose up -d postgres redis"
}

if (-not $SkipNpm) {
    Write-Host "[3/5] Installing frontend/workspace dependencies..."
    Invoke-CheckedCommand "npm install"
}

if (-not $SkipPython) {
    Write-Host "[4/5] Creating API virtual environment and installing dependencies..."
    if (-not (Test-Path "apps/api/.venv")) {
        python -m venv apps/api/.venv
    }

    & "apps/api/.venv/Scripts/python.exe" -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to upgrade pip"
    }

    & "apps/api/.venv/Scripts/python.exe" -m pip install -e apps/api
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to install API package"
    }
}

Write-Host "[5/5] Setup complete."
Write-Host "Run API: apps/api/.venv/Scripts/python.exe -m uvicorn app.main:app --reload --app-dir apps/api"
Write-Host "Run Web: npm run dev:web"
