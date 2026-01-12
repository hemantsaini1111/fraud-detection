# 🚀 Quick Start Guide

## The Problem You're Seeing

The dashboard shows: **"❌ API is not available"**

This means the API server needs to be started first!

---

## ✅ Solution: Start Both Servers

You need **TWO terminal windows** - one for the API, one for the dashboard.

### Step 1: Start API Server (Terminal 1)

**Option A: Using the script (Easiest)**
```bash
cd /Users/hemantsaini/Documents/upi-fraud-detection
./start_api.sh
```

**Option B: Manual**
```bash
cd /Users/hemantsaini/Documents/upi-fraud-detection
source venv/bin/activate
python api/main.py
```

**You should see:**
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**⚠️ Keep this terminal open!** Don't close it.

---

### Step 2: Start Dashboard (Terminal 2)

Open a **NEW terminal window** and run:

**Option A: Using the script (Easiest)**
```bash
cd /Users/hemantsaini/Documents/upi-fraud-detection
./start_dashboard.sh
```

**Option B: Manual**
```bash
cd /Users/hemantsaini/Documents/upi-fraud-detection
source venv/bin/activate
streamlit run dashboard/app.py
```

**The dashboard will:**
- Open automatically in your browser
- Show "✅ API is healthy" (instead of the error)
- Display all the features

---

## 📋 Complete Step-by-Step

1. **Open Terminal 1:**
   ```bash
   cd /Users/hemantsaini/Documents/upi-fraud-detection
   source venv/bin/activate
   python api/main.py
   ```
   ✅ Wait until you see "Uvicorn running on http://0.0.0.0:8000"

2. **Open Terminal 2 (NEW terminal):**
   ```bash
   cd /Users/hemantsaini/Documents/upi-fraud-detection
   source venv/bin/activate
   streamlit run dashboard/app.py
   ```
   ✅ Browser opens automatically

3. **Use the Dashboard:**
   - Go to "Transaction Analysis" to see all transactions
   - Go to "Manual Testing" to test individual transactions
   - Go to "Statistics" to see analytics

---

## 🔍 Verify API is Running

Before starting the dashboard, check if API is running:

```bash
curl http://localhost:8000/health
```

If you see JSON response, API is running ✅
If you see "Connection refused", API is not running ❌

---

## ⚠️ Common Issues

### Issue: "API is not available" error
**Solution:** Make sure API server is running in Terminal 1

### Issue: "Port 8000 already in use"
**Solution:** 
```bash
# Find what's using port 8000
lsof -ti:8000

# Kill it (replace PID with actual process ID)
kill -9 PID
```

### Issue: "Module not found"
**Solution:** Activate virtual environment first:
```bash
source venv/bin/activate
```

---

## 📝 Quick Reference

| What | Command |
|------|---------|
| Start API | `python api/main.py` |
| Start Dashboard | `streamlit run dashboard/app.py` |
| Activate venv | `source venv/bin/activate` |
| Check API health | `curl http://localhost:8000/health` |

---

## 🎯 Summary

**The error you're seeing means:**
- ✅ Dashboard is running correctly
- ❌ API server is NOT running

**Fix it by:**
1. Start API server (Terminal 1)
2. Start Dashboard (Terminal 2)
3. Both should work together!

The dashboard **needs** the API server to function. They work together! 🚀

