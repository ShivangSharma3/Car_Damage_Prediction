#!/bin/bash

# Car Damage Detection - Full Stack Startup Script
# This script starts both the Flask backend and React frontend

echo "=========================================="
echo "🚗 Car Damage Detection System"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo -e "${RED}❌ Virtual environment not found!${NC}"
    echo "Please run: python -m venv .venv"
    exit 1
fi

# Activate virtual environment
echo -e "${BLUE}📦 Activating virtual environment...${NC}"
source .venv/bin/activate

# Check if Flask dependencies are installed
echo -e "${BLUE}🔍 Checking Python dependencies...${NC}"
python -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Flask not found. Installing dependencies...${NC}"
    .venv/bin/pip install -r requirements.txt
fi

# Check if model exists
if [ ! -f "models/trained_model.h5" ]; then
    echo -e "${RED}❌ Model not found at models/trained_model.h5${NC}"
    echo "Please train the model first using: .venv/bin/python src/train.py"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed!${NC}"
    echo "Please install Node.js from https://nodejs.org/"
    exit 1
fi

# Check if frontend dependencies are installed
if [ ! -d "frontend/node_modules" ]; then
    echo -e "${BLUE}📦 Installing frontend dependencies...${NC}"
    cd frontend
    npm install
    cd ..
fi

# Create uploads directory if it doesn't exist
mkdir -p uploads

echo ""
echo -e "${GREEN}✅ All checks passed!${NC}"
echo ""
echo "=========================================="
echo "🚀 Starting servers..."
echo "=========================================="
echo ""

# Start Flask backend in background
echo -e "${BLUE}🔧 Starting Flask API (Backend)...${NC}"
.venv/bin/python app.py > backend.log 2>&1 &
BACKEND_PID=$!
echo -e "${GREEN}✅ Backend running on http://localhost:5001 (PID: $BACKEND_PID)${NC}"

# Wait for backend to start
echo "⏳ Waiting for backend to initialize..."
sleep 5

# Start React frontend in background
echo -e "${BLUE}⚛️  Starting React App (Frontend)...${NC}"
cd frontend
npm start > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..
echo -e "${GREEN}✅ Frontend running on http://localhost:3000 (PID: $FRONTEND_PID)${NC}"

echo ""
echo "=========================================="
echo "✅ System is running!"
echo "=========================================="
echo ""
echo -e "${GREEN}📱 Frontend:${NC} http://localhost:3000"
echo -e "${GREEN}🔧 Backend API:${NC} http://localhost:5001"
echo ""
echo "📋 View logs:"
echo "  - Backend: tail -f backend.log"
echo "  - Frontend: tail -f frontend.log"
echo ""
echo "🛑 To stop the servers:"
echo "  - kill $BACKEND_PID $FRONTEND_PID"
echo "  - Or run: ./stop.sh"
echo ""

# Save PIDs for later cleanup
echo $BACKEND_PID > .backend.pid
echo $FRONTEND_PID > .frontend.pid

echo "Press Ctrl+C to view logs (servers will continue running in background)"
echo ""

# Keep script running and show logs
trap "echo 'Logs can be viewed in backend.log and frontend.log'; exit 0" INT

tail -f backend.log frontend.log
