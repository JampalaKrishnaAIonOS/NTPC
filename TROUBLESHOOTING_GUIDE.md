# 🔧 Dashboard Troubleshooting Guide

## Quick Fixes

### If Dashboard Launch Fails:

#### Option 1: Manual Streamlit Launch (Recommended)
1. **Double-click** `start_streamlit_manual.bat`
2. **Wait** for Streamlit to start (you'll see it in a new window)
3. **Go back** to your React frontend and click "Dashboard"
4. **Dashboard should load** automatically

#### Option 2: Command Line Launch
```bash
# Open PowerShell/Command Prompt in project directory
streamlit run try.py --server.port 8501
```

#### Option 3: Use "Open Directly" Button
1. Click the **"Open Directly"** button in the error screen
2. This opens Streamlit in a new tab
3. You can then use the dashboard normally

## 🔍 Detailed Troubleshooting

### Step 1: Check Backend Server
```bash
# Test if backend is running
curl http://localhost:8000/health
# Should return: {"ok": true}
```

**If backend is not running:**
```bash
python server.py
```

### Step 2: Check Required Files
```bash
# Verify files exist
dir try.py
dir dadri.xlsx
```

**If files are missing:**
- Make sure you're in the correct directory: `C:\Users\J RISHI KRISHNA\Downloads\bot`
- Check if files were moved or deleted

### Step 3: Check Streamlit Installation
```bash
# Test Streamlit installation
python -c "import streamlit; print('Streamlit version:', streamlit.__version__)"
```

**If Streamlit is not installed:**
```bash
pip install streamlit
```

### Step 4: Check Dependencies
```bash
# Test required packages
python -c "import pandas as pd; import matplotlib.pyplot as plt; import plotly.express as px; print('All packages installed')"
```

**If packages are missing:**
```bash
pip install pandas matplotlib plotly
```

### Step 5: Test Manual Streamlit Launch
```bash
# Try launching Streamlit manually
streamlit run try.py --server.port 8501
```

**If this fails:**
- Check the error message in the terminal
- Make sure `dadri.xlsx` is in the same directory as `try.py`
- Check if port 8501 is already in use

## 🚨 Common Error Messages

### "Dashboard Launch Failed"
**Cause:** Backend can't launch Streamlit automatically
**Solution:** Use manual launch methods above

### "Unable to connect to the Streamlit dashboard"
**Cause:** Streamlit is not running on port 8501
**Solution:** Start Streamlit manually

### "try.py file not found"
**Cause:** File is missing or in wrong location
**Solution:** Check file location and run from correct directory

### "dadri.xlsx file not found"
**Cause:** Data file is missing
**Solution:** Ensure `dadri.xlsx` is in the project root

### "Port 8501 already in use"
**Cause:** Another Streamlit instance is running
**Solution:** 
```bash
# Kill existing Streamlit process
taskkill /f /im python.exe
# Or use a different port
streamlit run try.py --server.port 8502
```

## 🎯 Success Indicators

When everything works correctly:
- ✅ Backend server running on port 8000
- ✅ React frontend running on port 3000
- ✅ Streamlit running on port 8501
- ✅ Dashboard loads in iframe
- ✅ Interactive charts and data display

## 🔄 Alternative Workflows

### If Automatic Launch Keeps Failing:

1. **Always start Streamlit manually first:**
   ```bash
   streamlit run try.py --server.port 8501
   ```

2. **Then use the React frontend:**
   - Click "Dashboard" button
   - Dashboard should load immediately

3. **Or use direct access:**
   - Go directly to `http://localhost:8501`
   - Use the full Streamlit interface

## 📞 Getting Help

If you're still having issues:

1. **Check the browser console** (F12 → Console tab)
2. **Check the terminal** where you started the servers
3. **Try the manual launch** methods above
4. **Restart all services** in this order:
   - Stop all running processes (Ctrl+C)
   - Start backend: `python server.py`
   - Start Streamlit: `streamlit run try.py --server.port 8501`
   - Start frontend: `npm start`

## 🎉 Quick Success Test

To verify everything is working:

1. **Start Streamlit manually:**
   ```bash
   streamlit run try.py --server.port 8501
   ```

2. **Open browser to:** `http://localhost:8501`
   - Should see the April Coal Cost Analysis dashboard

3. **If that works, then:**
   - Start your React frontend: `npm start`
   - Click "Dashboard" button
   - Should embed the same dashboard

This confirms that the issue is with the automatic launch, not with Streamlit itself.
