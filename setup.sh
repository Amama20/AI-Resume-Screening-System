#!/bin/bash
# Quick start script for RecruitAI

echo "🚀 RecruitAI — Setup Script"
echo "============================"

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Check for Node
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found. Please install Node.js 18+"
    exit 1
fi

echo "✅ Python and Node.js found"

# Backend setup
echo ""
echo "📦 Setting up backend..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt -q

if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  Created backend/.env — please add your ANTHROPIC_API_KEY"
fi

cd ..

# Frontend setup
echo ""
echo "📦 Setting up frontend..."
cd frontend
npm install --silent

if [ ! -f ".env.local" ]; then
    cp .env.local.example .env.local
    echo "✅ Created frontend/.env.local"
fi

cd ..

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the app:"
echo "  Terminal 1 (backend):  cd backend && source venv/bin/activate && uvicorn main:app --reload --port 8000"
echo "  Terminal 2 (frontend): cd frontend && npm run dev"
echo ""
echo "Then open: http://localhost:3000"
