@echo off
echo ==========================================================
echo   Starting FloodGuard AI Full-Stack Platform
echo   Backend:  http://localhost:8000 (Swagger: /docs)
echo   Frontend: http://localhost:5173 (React 19 + Tailwind v4)
echo ==========================================================

REM Start FastAPI Backend in new window
start "FloodGuard Backend (FastAPI)" cmd /k "python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload"

REM Start React Frontend in current window
cd frontend
npm run dev -- --port 5173 --host 127.0.0.1
