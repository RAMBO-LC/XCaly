@echo off
echo Starting CalyX Ai...

start "CalyX Backend(new)" cmd /k "cd "ai_engine(new)" && pip install -r requirements.txt && python main.py"
start "CalyX Frontend" cmd /k "cd frontend && npm run dev"

echo Services started!
echo Frontend: http://localhost:3000
echo Backend: http://localhost:8000/docs
