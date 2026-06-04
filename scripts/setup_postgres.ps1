#!/usr/bin/env pwsh
# Configura PostgreSQL local para SIGAD: contraseña postgres, base sigad_db, restaura pg_hba.
$ErrorActionPreference = "Stop"

$pgVersions = @(17, 18, 16)
$psql = $null
$dataDir = $null
foreach ($v in $pgVersions) {
    $candidate = "C:\Program Files\PostgreSQL\$v\bin\psql.exe"
    if (Test-Path $candidate) {
        $psql = $candidate
        $dataDir = "C:\Program Files\PostgreSQL\$v\data"
        break
    }
}
if (-not $psql) {
    Write-Host "[ERROR] No se encontro psql. Instala PostgreSQL 16+." -ForegroundColor Red
    exit 1
}

$pgHba = Join-Path $dataDir "pg_hba.conf"
$backup = "$pgHba.sigad.bak"
$targetPassword = "Proyectos"
$dbName = "sigad_db"
$serviceName = (Get-Service -Name "postgresql-x64-*" -ErrorAction SilentlyContinue | Select-Object -First 1).Name

function Invoke-Psql([string]$sql, [string]$database = "postgres") {
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        & $psql -U postgres -h 127.0.0.1 -p 5432 -d $database -v ON_ERROR_STOP=1 -c $sql 2>$null
        if ($LASTEXITCODE -ne 0) { throw "psql fallo: $sql" }
    } finally {
        $ErrorActionPreference = $prev
    }
}

function Reload-Postgres {
    if ($serviceName) {
        Restart-Service $serviceName -Force
        Start-Sleep -Seconds 4
        return
    }
    $pgCtl = Join-Path (Split-Path $psql) "pg_ctl.exe"
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    & $pgCtl reload -D $dataDir 2>$null | Out-Null
    $ErrorActionPreference = $prev
    Start-Sleep -Seconds 2
}

Write-Host "`n[SIGAD] Configurando PostgreSQL ($psql)..." -ForegroundColor Cyan

# Probar conexion con contraseña objetivo
$env:PGPASSWORD = $targetPassword
$ErrorActionPreference = "Continue"
& $psql -U postgres -h 127.0.0.1 -p 5432 -d postgres -c "SELECT 1" 2>$null | Out-Null
$pgOk = $LASTEXITCODE -eq 0
$ErrorActionPreference = "Stop"
if ($pgOk) {
    Write-Host "[OK] PostgreSQL ya acepta la contraseña '$targetPassword'" -ForegroundColor Green
} else {
    Write-Host "[*] Ajustando contraseña de usuario postgres (metodo trust temporal)..." -ForegroundColor Yellow
    if (-not (Test-Path $backup)) {
        Copy-Item $pgHba $backup -Force
    }
    $content = Get-Content $pgHba -Raw
    $content = $content -replace '(?m)^host\s+all\s+all\s+127\.0\.0\.1/32\s+\S+', 'host    all             all             127.0.0.1/32            trust'
    $content = $content -replace '(?m)^host\s+all\s+all\s+::1/128\s+\S+', 'host    all             all             ::1/128                 trust'
    Set-Content $pgHba $content -NoNewline
    Reload-Postgres

    Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
    Invoke-Psql "ALTER USER postgres WITH PASSWORD '$targetPassword';"
    Invoke-Psql "ALTER USER postgres WITH LOGIN;"

    Copy-Item $backup $pgHba -Force
    Reload-Postgres
    Write-Host "[OK] Contraseña de postgres establecida en '$targetPassword'" -ForegroundColor Green
}

$env:PGPASSWORD = $targetPassword
$ErrorActionPreference = "Continue"
$exists = (& $psql -U postgres -h 127.0.0.1 -p 5432 -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='$dbName'" 2>$null | Out-String).Trim()
$ErrorActionPreference = "Stop"
if ($exists -ne "1") {
    Invoke-Psql "CREATE DATABASE $dbName ENCODING 'UTF8';"
    Write-Host "[OK] Base de datos '$dbName' creada" -ForegroundColor Green
} else {
    Write-Host "[OK] Base de datos '$dbName' ya existe" -ForegroundColor Green
}

Write-Host "[OK] PostgreSQL listo para SIGAD`n" -ForegroundColor Green
