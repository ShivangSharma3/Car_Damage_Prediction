#!/bin/bash

# Car Damage Detection - Stop Script
# This script stops both Flask backend and React frontend servers

echo "🛑 Stopping Car Damage Detection System..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

# Kill backend
if [ -f ".backend.pid" ]; then
    BACKEND_PID=$(cat .backend.pid)
    if ps -p $BACKEND_PID > /dev/null 2>&1; then
        kill $BACKEND_PID
        echo -e "${GREEN}✅ Backend stopped (PID: $BACKEND_PID)${NC}"
    else
        echo -e "${RED}⚠️  Backend was not running${NC}"
    fi
    rm .backend.pid
fi

# Kill frontend
if [ -f ".frontend.pid" ]; then
    FRONTEND_PID=$(cat .frontend.pid)
    if ps -p $FRONTEND_PID > /dev/null 2>&1; then
        kill $FRONTEND_PID
        echo -e "${GREEN}✅ Frontend stopped (PID: $FRONTEND_PID)${NC}"
    else
        echo -e "${RED}⚠️  Frontend was not running${NC}"
    fi
    rm .frontend.pid
fi

# Also kill any node processes running react-scripts (in case)
pkill -f "react-scripts start" 2>/dev/null && echo -e "${GREEN}✅ React dev server stopped${NC}"

# Kill any Python Flask processes
pkill -f "flask run\|app.py" 2>/dev/null && echo -e "${GREEN}✅ Flask server stopped${NC}"

echo ""
echo "✅ All servers stopped!"
