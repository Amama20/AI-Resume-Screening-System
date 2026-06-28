@echo off
echo RecruitAI - Setup Script
echo ========================

echo Setting up backend...
cd backend
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt -q

if not exist ".env" (
    copy .env.example .env
    echo Created backend\.env - please add your ANTHROPIC_API_KEY
)

cd ..

echo Setting up frontend...
cd frontend
npm install --silent

if not exist ".env.local" (
    copy .env.local.example .env.local
)

cd ..

echo.
echo Setup complete!
echo.
echo To start the app:
echo   Terminal 1 (backend):  cd backend ^&^& venv\Scripts\activate ^&^& uvicorn main:app --reload --port 8000
echo   Terminal 2 (frontend): cd frontend ^&^& npm run dev
echo.
echo Then open: http://localhost:3000
pause
