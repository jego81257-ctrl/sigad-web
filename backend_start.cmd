@echo off
chcp 65001 >nul
cd /d "%~dp0backend"
pip install -q -r requirements.txt 2>nul
echo.
echo [SIGAD] Backend:  http://localhost:8000
echo [SIGAD] API Docs: http://localhost:8000/docs
echo [SIGAD] Login:    admin / admin123
echo.
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
