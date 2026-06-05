# Lanzador SIGAD — funciona en PowerShell con:  .\Iniciar_SIGAD.ps1
# También:  cmd /c Iniciar_SIGAD.bat
$bat = Join-Path $PSScriptRoot "Iniciar_SIGAD.bat"
if (-not (Test-Path $bat)) {
    Write-Host "[ERROR] No se encontro Iniciar_SIGAD.bat" -ForegroundColor Red
    exit 1
}
cmd /c "`"$bat`""
