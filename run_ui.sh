#!/bin/bash
# XMusic UI Startup Script for Mac/Linux

echo ""
echo "===================================="
echo "  XMusic - Dance to Music Generator"
echo "===================================="
echo ""

# Check if virtual environment exists
if [ ! -f "virt/bin/activate" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please ensure virt/ folder exists"
    exit 1
fi

# Activate virtual environment
source virt/bin/activate

echo ""
echo "Checking Flask installation..."
pip show Flask > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Flask not found. Installing dependencies..."
    pip install -r requirements_ui.txt
    if [ $? -ne 0 ]; then
        echo "Error: Failed to install dependencies"
        exit 1
    fi
fi

echo ""
echo "Starting XMusic UI Server..."
echo ""
echo "===================================="
echo "  Server running at:"
echo "  http://localhost:5000"
echo "===================================="
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
