# FloodGuard AI Development Server Launcher (PowerShell)
# This launches the FastAPI backend on port 8000 and the React Vite frontend on port 5173.

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  Starting FloodGuard AI Full-Stack Platform" -ForegroundColor Cyan
Write-Host "  Backend:  http://localhost:8000 (FastAPI Swagger: /docs)" -ForegroundColor Blue
Write-Host "  Frontend: http://localhost:5173 (React 19 + Tailwind v4)" -ForegroundColor Blue
Write-Host "==========================================================" -ForegroundColor Cyan

# Start FastAPI backend in a separate background job or window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload"

# Start Vite React Frontend
Set-Location -Path "frontend"
npm run dev -- --port 5173 --host 127.0.0.1
