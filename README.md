# UPI Fraud Detection System

A comprehensive fraud detection system for UPI transactions using rule-based and machine learning approaches.

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

**Option 1: Automated Setup (Recommended)**
```bash
./setup.sh
```

**Option 2: Manual Setup**

1. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # or
   venv\Scripts\activate  # On Windows
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate transaction data:**
   ```bash
   python generate_data.py
   ```

4. **Train the ML model:**
   ```bash
   python ml/train_model.py
   ```

## 📋 Running the Application

### 1. Start the API Server

In one terminal (with virtual environment activated):
```bash
source venv/bin/activate  # If not already activated
python api/main.py
```

The API will be available at `http://localhost:8000`

### 2. Start the Dashboard

In another terminal (with virtual environment activated):
```bash
source venv/bin/activate  # If not already activated
streamlit run dashboard/app.py
```

The dashboard will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
upi-fraud-detection/
│
├── data/
│   └── transactions.csv          # Transaction dataset
│
├── model/
│   └── fraud_model.pkl          # Trained ML model
│
├── rules/
│   └── rule_engine.py          # Rule-based fraud detection
│
├── ml/
│   └── train_model.py          # ML model training script
│
├── api/
│   └── main.py                  # FastAPI server
│
├── dashboard/
│   └── app.py                   # Streamlit dashboard
│
├── generate_data.py             # Data generation script
├── requirements.txt             # Python dependencies
├── setup.sh                     # Automated setup script
└── README.md                     # This file
```

## 🔧 API Endpoints

### Health Check
```
GET /health
```

### Check Transaction
```
POST /check-transaction
Content-Type: application/json

{
  "user_id": "USER001",
  "amount": 15000.0,
  "hour_of_day": 3,
  "is_new_payee": 1,
  "failed_attempts": 2,
  "location_change": 1,
  "device_change": 0
}
```

Response:
```json
{
  "risk_score": 75.5,
  "decision": "OTP",
  "rule_score": 55.0,
  "ml_probability": 0.5125,
  "triggered_rules": ["amount_threshold", "new_payee_high_amount"]
}
```

## 📊 Features

- **Rule-Based Detection**: 5 fraud detection rules with configurable thresholds
- **Machine Learning**: Logistic Regression model for fraud prediction
- **Hybrid Scoring**: Combines rule scores and ML probabilities
- **Decision System**: Returns ALLOW, OTP, or BLOCK decisions
- **Interactive Dashboard**: Real-time transaction analysis and visualization

## 🛠️ Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues and solutions.

## 📝 Notes

- Always activate the virtual environment before running commands
- The API server must be running for the dashboard to work
- Ensure `data/transactions.csv` exists before training the model
- The ML model must be trained before using the API

## 🔒 Virtual Environment

**Important:** This project uses a virtual environment to avoid conflicts with system Python packages.

**Activate virtual environment:**
```bash
source venv/bin/activate
```

**Deactivate virtual environment:**
```bash
deactivate
```

**Note:** You need to activate the virtual environment in each new terminal session.

