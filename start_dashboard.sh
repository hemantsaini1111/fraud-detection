#!/bin/bash

echo "========================================="
echo "Starting UPI Fraud Detection Dashboard"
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

# Check if dashboard file exists
if [ ! -f "dashboard/app.py" ]; then
    echo "❌ Dashboard file not found!"
    exit 1
fi

echo "✅ Virtual environment activated"
echo "✅ Starting dashboard on http://localhost:8501"
echo ""
echo "📝 Make sure the API server is running first!"
echo "📝 The dashboard will open automatically in your browser"
echo ""
echo "Press Ctrl+C to stop the dashboard"
echo "========================================="
echo ""

# Start the dashboard
streamlit run dashboard/app.py

