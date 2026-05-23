#!/bin/bash

# ============================================
# Personalized Learning System - Setup Script
# ============================================
# This script sets up the virtual environment
# and installs all required dependencies.
# ============================================

echo "========================================"
echo "  Personalized Learning System Setup"
echo "========================================"
echo ""

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Check Python installation
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "[ERROR] Python is not installed. Please install Python 3.8+ first."
    exit 1
fi

echo "[INFO] Using Python: $($PYTHON --version)"

# Create virtual environment for backend
echo ""
echo "[STEP 1] Creating Python virtual environment..."
cd backend
$PYTHON -m venv venv

# Activate virtual environment
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]] || [[ -f "venv/Scripts/activate" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

echo "[STEP 2] Installing Python dependencies..."
pip install -r requirements.txt --quiet

echo "[INFO] Backend dependencies installed successfully."

cd "$SCRIPT_DIR"

# Install frontend dependencies
echo ""
echo "[STEP 3] Installing frontend dependencies..."

if command -v node &> /dev/null; then
    echo "[INFO] Using Node.js: $(node --version)"
else
    echo "[ERROR] Node.js is not installed. Please install Node.js 16+ first."
    exit 1
fi

cd frontend

if command -v pnpm &> /dev/null; then
    pnpm install --silent
elif command -v yarn &> /dev/null; then
    yarn install --silent
else
    npm install --silent
fi

echo "[INFO] Frontend dependencies installed successfully."

cd "$SCRIPT_DIR"

echo ""
echo "========================================"
echo "  Setup Complete!"
echo "========================================"
echo ""
echo "  To start the system, run:"
echo "    ./start.sh"
echo ""
echo "  Default accounts:"
echo "    Admin:   admin / admin123"
echo "    Teacher: teacher / teacher123"
echo "    Student: student / student123"
echo ""
