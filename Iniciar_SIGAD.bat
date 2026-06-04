@echo off
chcp 65001 >nul
cd /d "%~dp0"
title SIGAD OS v3

REM Node.js oficial primero (evita conflicto con el Node embebido de Cursor)
if exist "%ProgramFiles%\nodejs\" set "PATH=%ProgramFiles%\nodejs;%PATH%"

echo.
echo =========================================
echo   SIGAD OS v3 - Iniciando...
echo =========================================
echo.

REM --- PostgreSQL ---
echo [*] Configurando PostgreSQL...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup_postgres.ps1"
if errorlevel 1 (
    echo.
    echo [ERROR] No se pudo preparar PostgreSQL.
    echo         Verifica que el servicio postgresql-x64-* este en ejecucion.
    pause
    exit /b 1
)

REM --- Archivos .env ---
if not exist "%~dp0backend\.env" (
    copy /Y "%~dp0.env.example" "%~dp0backend\.env" >nul 2>&1
)
if not exist "%~dp0frontend\.env" (
    echo VITE_API_URL=http://localhost:8000> "%~dp0frontend\.env"
)

REM --- Liberar puertos si un arranque anterior quedo activo ---
echo [*] Comprobando puertos 8000 y 5173...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\liberar_puertos.ps1" >nul 2>&1

REM --- Buscar npm ---
set "NPM="
where npm >nul 2>&1 && set "NPM=npm"
if not defined NPM if exist "%ProgramFiles%\nodejs\npm.cmd" set "NPM=%ProgramFiles%\nodejs\npm.cmd"
if not defined NPM if exist "%ProgramFiles(x86)%\nodejs\npm.cmd" set "NPM=%ProgramFiles(x86)%\nodejs\npm.cmd"
if not defined NPM if exist "%LOCALAPPDATA%\Programs\node\npm.cmd" set "NPM=%LOCALAPPDATA%\Programs\node\npm.cmd"

REM --- Backend (ventana propia) ---
echo [*] Iniciando Backend (puerto 8000)...
start "SIGAD Backend" cmd /k "cd /d "%~dp0backend" && pip install -q -r requirements.txt 2>nul && echo. && echo [SIGAD] Backend:  http://localhost:8000 && echo [SIGAD] API Docs: http://localhost:8000/docs && echo [SIGAD] Login:    admin / admin123 && echo. && python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"

timeout /t 6 /nobreak >nul

REM --- Frontend (ventana propia) ---
if defined NPM (
    echo [*] Iniciando Frontend (puerto 5173)...
    start "SIGAD Frontend" cmd /k "cd /d "%~dp0frontend" && call "%NPM%" install 2>nul && echo. && echo [SIGAD] Frontend: http://localhost:5173 && echo [SIGAD] Si esta ventana se cierra, el navegador mostrara error en 5173 && echo. && call "%NPM%" run dev -- --host 127.0.0.1"
) else (
    echo [AVISO] Node.js/npm no encontrado - solo backend activo.
    echo         Instala Node 18+ desde https://nodejs.org
)

echo.
echo =========================================
echo   Listo
echo =========================================
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8000/docs
echo   Usuario:  admin  /  Clave: admin123
echo   Base datos: PostgreSQL sigad_db
echo =========================================
echo.
echo Se abrieron ventanas para Backend y Frontend.
echo Puedes cerrar esta ventana; los servicios siguen corriendo.
echo.
pause
