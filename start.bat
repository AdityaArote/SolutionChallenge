@echo off
echo =========================================
echo   Starting FairLens - Backend + Frontend
echo =========================================

echo.
echo [1/2] Starting FastAPI Backend on port 8000...
start "FairLens Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 2 /nobreak >nul

echo [2/2] Starting Vite Frontend on port 5173...
start "FairLens Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo =========================================
echo  Backend:  http://localhost:8000
echo  API Docs: http://localhost:8000/docs
echo  Frontend: http://localhost:5173
echo =========================================
echo.
echo Both servers launched in separate windows.
pause
