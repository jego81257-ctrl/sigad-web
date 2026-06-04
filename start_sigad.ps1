#!/usr/bin/env pwsh
# SIGAD OS — Inicio local con PostgreSQL
# Si PowerShell bloquea scripts, usa:  Iniciar_SIGAD.bat  (doble clic)
$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

Write-Host "`n=========================================" -ForegroundColor Cyan
Write-Host " SIGAD OS v3 — PostgreSQL" -ForegroundColor Cyan
Write-Host "=========================================`n" -ForegroundColor Cyan

$pgService = Get-Service -Name "postgresql-x64-*" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($pgService -and $pgService.Status -ne "Running") {
    Write-Host "[*] Iniciando servicio $($pgService.Name)..." -ForegroundColor Yellow
    Start-Service $pgService.Name
    Start-Sleep -Seconds 3
}

$setupScript = Join-Path $scriptDir "scripts\setup_postgres.ps1"
if (Test-Path $setupScript) {
    & $setupScript
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$backendEnv = Join-Path $scriptDir "backend\.env"
if (-not (Test-Path $backendEnv)) {
    Copy-Item (Join-Path $scriptDir ".env.example") $backendEnv -ErrorAction SilentlyContinue
}
if (-not (Test-Path $backendEnv)) {
    @"
DB_HOST=localhost
DB_NAME=sigad_db
DB_USER=postgres
DB_PASSWORD=Proyectos
DB_PORT=5432
ENVIRONMENT=development
SECRET_KEY=dev-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=480
"@ | Set-Content $backendEnv -Encoding UTF8
}

$frontendEnv = Join-Path $scriptDir "frontend\.env"
if (-not (Test-Path $frontendEnv)) {
    "VITE_API_URL=http://localhost:8000" | Set-Content $frontendEnv -Encoding UTF8
}

$npm = $null
foreach ($p in @(
    "npm",
    "$env:ProgramFiles\nodejs\npm.cmd",
    "$env:ProgramFiles(x86)\nodejs\npm.cmd",
    "$env:LOCALAPPDATA\Programs\node\npm.cmd"
)) {
    if (Get-Command $p -ErrorAction SilentlyContinue) { $npm = $p; break }
}

Write-Host "[*] Iniciando Backend (PostgreSQL, puerto 8000)..." -ForegroundColor Yellow
$backendPath = Join-Path $scriptDir "backend"
$backendCmd = @"
Set-Location '$backendPath'
pip install -q -r requirements.txt 2>`$null
Write-Host '[SIGAD] Backend:  http://localhost:8000' -ForegroundColor Green
Write-Host '[SIGAD] API Docs: http://localhost:8000/docs' -ForegroundColor Green
Write-Host '[SIGAD] BD:       PostgreSQL sigad_db' -ForegroundColor Cyan
Write-Host '[SIGAD] Login:    admin / admin123' -ForegroundColor Cyan
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd

Start-Sleep -Seconds 6

if ($npm) {
    Write-Host "[*] Iniciando Frontend (puerto 5173)..." -ForegroundColor Yellow
    $frontendPath = Join-Path $scriptDir "frontend"
    $frontendCmd = @"
Set-Location '$frontendPath'
& '$npm' install 2>`$null
Write-Host '[SIGAD] Frontend: http://localhost:5173' -ForegroundColor Green
& '$npm' run dev
"@
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd
} else {
    Write-Host "[AVISO] Node.js/npm no encontrado. Solo backend en http://localhost:8000" -ForegroundColor Yellow
}

Write-Host "`n=========================================" -ForegroundColor Green
Write-Host " Frontend: http://localhost:5173" -ForegroundColor White
Write-Host " Backend:  http://localhost:8000/docs" -ForegroundColor White
Write-Host " Usuario: admin  |  Clave: admin123" -ForegroundColor White
Write-Host " PostgreSQL: sigad_db (postgres/Proyectos)" -ForegroundColor White
Write-Host "=========================================`n" -ForegroundColor Green
