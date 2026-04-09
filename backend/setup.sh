#!/bin/bash

# Setup script for Everyday Paper project
set -e

echo "Setting up Everyday Paper backend..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing Python dependencies..."
pip install -r requirements.txt

echo "Backend setup completed!"
echo ""
echo "To activate the environment manually, run:"
echo "  source venv/bin/activate"
echo ""
echo "To test Claude CLI integration:"
echo "  python test_claude_integration.py"
echo ""
echo "To run the development server:"
echo "  uvicorn app.main:app --reload --port 8000"