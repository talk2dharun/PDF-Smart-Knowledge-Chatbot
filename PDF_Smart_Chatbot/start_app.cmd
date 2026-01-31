@echo off
echo Starting PDF Smart Chatbot...

start "Backend Server" cmd /k "cd backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"
start "Frontend Server" cmd /k "cd frontend && npm run dev"

echo Servers started in separate windows.
echo Opening Browser...
timeout /t 5
start http://localhost:5173
