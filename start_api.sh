#!/bin/bash

echo "========================================="
echo "Starting UPI Fraud Detection API Server"
echo "========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if API file exists
if [ ! -f "api/main.py" ]; then
    echo "❌ API file not found!"
    exit 1
fi

echo "✅ Virtual environment activated"
echo "✅ Starting API server on http://localhost:8000"
echo ""
echo "📝 Keep this terminal open!"
echo "📝 Open another terminal to start the dashboard"
echo ""
echo "Press Ctrl+C to stop the server"
echo "========================================="
echo ""

# Start the API server
python api/main.py

