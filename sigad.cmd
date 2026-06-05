@echo off
REM Permite iniciar SIGAD desde PowerShell sin .\  (ej: sigad)
cd /d "%~dp0"
call "%~dp0Iniciar_SIGAD.bat"
