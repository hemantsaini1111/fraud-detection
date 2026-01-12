# Troubleshooting Guide

## Common Errors and Solutions

### Error 0: `externally-managed-environment` or `This environment is externally managed`

**Problem:** macOS (Homebrew) prevents installing packages system-wide to protect the system Python.

**Solution:** Use a virtual environment (already created for you):
```bash
# Activate the virtual environment
source venv/bin/activate

# Now install packages (they'll go into venv, not system)
pip install -r requirements.txt
```

**Important:** Always activate the virtual environment before running any Python commands:
```bash
source venv/bin/activate  # Do this first!
python api/main.py
streamlit run dashboard/app.py
```

---

### Error 1: `ModuleNotFoundError: No module named 'streamlit'`

**Problem:** Required Python packages are not installed.

**Solution:**
```bash
# First, activate virtual environment
source venv/bin/activate

# Then install all dependencies
pip install -r requirements.txt

# Or install individually
pip install streamlit plotly pandas numpy scikit-learn fastapi uvicorn requests
```

---

### Error 2: `ML model not found` or `fraud_model.pkl not found`

**Problem:** The ML model hasn't been trained yet.

**Solution:**
```bash
# First, generate the data (if not done)
python generate_data.py

# Then train the model
python ml/train_model.py
```

---

### Error 3: `API is not available` or Connection errors

**Problem:** The FastAPI server is not running.

**Solution:**
```bash
# Start the API server in one terminal
python api/main.py

# Or using uvicorn directly
uvicorn api.main:app --reload
```

The API should be running on `http://localhost:8000`

---

### Error 4: `No transaction data found` or `transactions.csv not found`

**Problem:** Transaction data hasn't been generated.

**Solution:**
```bash
# Generate synthetic transaction data
python generate_data.py
```

---

### Error 5: `Error loading transactions` or path issues

**Problem:** File path resolution issues.

**Solution:** Make sure you're running commands from the project root directory:
```bash
cd /Users/hemantsaini/Documents/upi-fraud-detection
streamlit run dashboard/app.py
```

---

### Error 6: `Column 'fraud' not found` or missing columns

**Problem:** The CSV file has wrong column names or format.

**Solution:**
```bash
# Regenerate the data with correct format
python generate_data.py
```

This will create a CSV with columns:
- transaction_id
- user_id
- amount
- hour_of_day
- is_new_payee
- failed_attempts
- location_change
- device_change
- fraud

---

## Complete Setup Steps

If you're starting fresh, follow these steps in order:

1. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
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

5. **Start the API server (in one terminal):**
   ```bash
   source venv/bin/activate  # Activate venv first!
   python api/main.py
   ```

6. **Start the dashboard (in another terminal):**
   ```bash
   source venv/bin/activate  # Activate venv first!
   streamlit run dashboard/app.py
   ```

**Remember:** You must activate the virtual environment (`source venv/bin/activate`) in each new terminal session!

---

## Quick Setup Script

You can also use the automated setup script:

```bash
./setup.sh
```

This will:
- Install all dependencies
- Generate transaction data
- Train the ML model

---

## Verifying Installation

Check if everything is set up correctly:

```bash
# Check if data exists
ls -la data/transactions.csv

# Check if model exists
ls -la model/fraud_model.pkl

# Test API health (after starting API)
curl http://localhost:8000/health
```

---

## Still Having Issues?

1. **Check Python version:**
   ```bash
   python3 --version  # Should be 3.8 or higher
   ```

2. **Check if ports are available:**
   - API uses port 8000
   - Dashboard uses port 8501 (default)

3. **Check error messages carefully:**
   - Read the full error traceback
   - Look for specific module or file names mentioned

4. **Verify file structure:**
   ```
   upi-fraud-detection/
   ├── data/
   │   └── transactions.csv
   ├── model/
   │   └── fraud_model.pkl
   ├── api/
   │   └── main.py
   ├── dashboard/
   │   └── app.py
   └── requirements.txt
   ```

