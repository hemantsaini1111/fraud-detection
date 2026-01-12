# ✅ Setup Complete!

## What I've Done Automatically:

✅ **Created virtual environment** (`venv/`)
✅ **Installed all dependencies** (streamlit, plotly, fastapi, sklearn, etc.)
✅ **Generated transaction data** (3000 transactions in `data/transactions.csv`)
✅ **Trained ML model** (93.33% accuracy, saved to `model/fraud_model.pkl`)

## What You Need to Do Manually:

### Step 1: Start the API Server

Open **Terminal 1** and run:
```bash
cd /Users/hemantsaini/Documents/upi-fraud-detection
source venv/bin/activate
python api/main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal open!** The API server must be running.

---

### Step 2: Start the Dashboard

Open **Terminal 2** (new terminal window) and run:
```bash
cd /Users/hemantsaini/Documents/upi-fraud-detection
source venv/bin/activate
streamlit run dashboard/app.py
```

The dashboard will automatically open in your browser at `http://localhost:8501`

---

## Quick Reference Commands

### Activate Virtual Environment
```bash
source venv/bin/activate
```

### Start API Server
```bash
python api/main.py
```

### Start Dashboard
```bash
streamlit run dashboard/app.py
```

### Deactivate Virtual Environment (when done)
```bash
deactivate
```

---

## Verification

✅ **Data Generated:** 3000 transactions (300 fraud, 2700 legitimate)
✅ **Model Trained:** 93.33% accuracy
✅ **Dependencies:** All installed in virtual environment
✅ **Files Created:**
   - `data/transactions.csv` ✓
   - `model/fraud_model.pkl` ✓

---

## Next Steps

1. **Start API** (Terminal 1) - Required for dashboard to work
2. **Start Dashboard** (Terminal 2) - Opens in browser automatically
3. **Test the system:**
   - Go to "Transaction Analysis" page to see all transactions
   - Go to "Manual Testing" page to test individual transactions
   - Go to "Statistics" page to see analytics

---

## Troubleshooting

If you see errors:

1. **"API is not available"** → Make sure API server is running (Step 1)
2. **"Module not found"** → Activate virtual environment: `source venv/bin/activate`
3. **Port already in use** → Stop other services using ports 8000 or 8501

---

## Summary

**✅ Automated (Done):**
- Virtual environment setup
- Package installation
- Data generation
- Model training

**⚠️ Manual (You need to do):**
- Start API server (Terminal 1)
- Start Dashboard (Terminal 2)

Everything is ready! Just start the two servers and you're good to go! 🚀

