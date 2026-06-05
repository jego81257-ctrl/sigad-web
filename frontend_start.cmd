@echo off
chcp 65001 >nul
cd /d "%~dp0frontend"
call npm install
if errorlevel 1 (
  echo.
  echo [ERROR] npm install falló.
  pause
  exit /b 1
)
echo.
echo [SIGAD] Frontend: http://localhost:5173
echo [SIGAD] Si esta ventana se cierra, el navegador mostrara error en 5173
echo.
call npm run dev -- --host 127.0.0.1
