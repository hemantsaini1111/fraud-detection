#!/bin/bash

echo "========================================="
echo "UPI Fraud Detection - Setup Script"
echo "========================================="
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python3 found: $(python3 --version)"
echo ""

# Step 1: Create virtual environment
echo "Step 1: Creating virtual environment..."
echo "-----------------------------------"
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists. Skipping creation."
else
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Failed to create virtual environment"
        exit 1
    fi
    echo "✅ Virtual environment created"
fi
echo ""

# Step 2: Activate virtual environment
echo "Step 2: Activating virtual environment..."
echo "-----------------------------------"
source venv/bin/activate

if [ $? -ne 0 ]; then
    echo "❌ Failed to activate virtual environment"
    exit 1
fi

echo "✅ Virtual environment activated"
echo ""

# Step 3: Upgrade pip
echo "Step 3: Upgrading pip..."
echo "-----------------------------------"
python -m pip install --upgrade pip
echo ""

# Step 4: Install dependencies
echo "Step 4: Installing dependencies..."
echo "-----------------------------------"
python -m pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed successfully"
echo ""

# Step 5: Generate transaction data
echo "Step 5: Generating transaction data..."
echo "-----------------------------------"
python generate_data.py

if [ $? -ne 0 ]; then
    echo "❌ Failed to generate transaction data"
    exit 1
fi

echo "✅ Transaction data generated"
echo ""

# Step 6: Train ML model
echo "Step 6: Training ML model..."
echo "-----------------------------------"
python ml/train_model.py

if [ $? -ne 0 ]; then
    echo "❌ Failed to train ML model"
    exit 1
fi

echo "✅ ML model trained"
echo ""

echo "========================================="
echo "✅ Setup completed successfully!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Start the API server:"
echo "   python api/main.py"
echo ""
echo "3. In another terminal (with venv activated), start the dashboard:"
echo "   source venv/bin/activate"
echo "   streamlit run dashboard/app.py"
echo ""
