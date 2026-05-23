#!/bin/bash

# ============================================
# Personalized Learning System - Start Script
# ============================================
# This script starts both the backend and
# frontend servers for the learning system.
# ============================================

echo "========================================"
echo "  Starting Personalized Learning System"
echo "========================================"
echo ""

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

cleanup() {
    echo ""
    echo "[INFO] Shutting down servers..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
    fi
    echo "[INFO] All servers stopped."
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start backend server
echo "[STEP 1] Starting backend server on port 8000..."
cd "$SCRIPT_DIR/backend"

if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]] || [[ -f "venv/Scripts/activate" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

python main.py &
BACKEND_PID=$!
echo "[INFO] Backend server started (PID: $BACKEND_PID)"

# Wait for backend to be ready
sleep 2

# Start frontend server
echo ""
echo "[STEP 2] Starting frontend server on port 3000..."
cd "$SCRIPT_DIR/frontend"

if command -v pnpm &> /dev/null; then
    pnpm dev &
elif command -v yarn &> /dev/null; then
    yarn dev &
else
    npm run dev &
fi
FRONTEND_PID=$!
echo "[INFO] Frontend server started (PID: $FRONTEND_PID)"

echo ""
echo "========================================"
echo "  System is running!"
echo "========================================"
echo ""
echo "  Frontend: http://localhost:3000"
echo "  Backend:  http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo "  Default accounts:"
echo "    Admin:   admin / admin123"
echo "    Teacher: teacher / teacher123"
echo "    Student: student / student123"
echo ""
echo "  Press Ctrl+C to stop all servers"
echo "========================================"
echo ""

# Wait for processes
wait
