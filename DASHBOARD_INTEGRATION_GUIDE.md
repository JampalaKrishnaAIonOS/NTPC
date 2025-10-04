# Dashboard Integration Guide

## Overview
This guide explains how to run the integrated dashboard system where the frontend (React) embeds the Streamlit dashboard (try.py) when users click the Dashboard button.

## Architecture
- **Frontend (React)**: Running on port 3000
- **Backend (Node.js/Python)**: Running on port 8000  
- **Streamlit Dashboard**: Running on port 8501 (try.py)

## Setup Instructions

### 1. Start the Streamlit Dashboard
Run the Streamlit app on port 8501:

**Windows:**
```bash
run_streamlit.bat
```

**Linux/Mac:**
```bash
./run_streamlit.sh
```

**Manual command:**
```bash
streamlit run try.py --server.port 8501 --server.headless true
```

### 2. Start the Backend Server
Make sure your backend is running on port 8000:
```bash
# Your backend startup command here
```

### 3. Start the Frontend
Start the React frontend on port 3000:
```bash
npm start
```

## How It Works

1. **User clicks "Dashboard" button** in the frontend navigation
2. **Frontend navigates** to `#dashboard` route
3. **Dashboard component loads** and embeds the Streamlit app via iframe from localhost:8501
4. **Streamlit app** (try.py) displays the April Coal Cost Analysis dashboard

## Features

### Dashboard Component Features:
- ✅ **Automatic embedding** of Streamlit app from localhost:8501
- ✅ **Loading state** with spinner and helpful messages
- ✅ **Error handling** with troubleshooting instructions
- ✅ **Responsive design** with proper iframe sizing
- ✅ **Navigation buttons** (Home, Open in New Tab)
- ✅ **Updated title** reflecting the April Coal Cost Analysis

### Streamlit Dashboard Features:
- 📊 **April 2025 Coal Cost Analysis**
- 📈 **Interactive charts and metrics**
- 💰 **Cost breakdowns by grade**
- 📋 **Benchmark comparisons**
- 🎯 **Real-time data visualization**

## Troubleshooting

### If Dashboard Doesn't Load:

1. **Check Streamlit is running:**
   ```bash
   # Verify try.py is running on port 8501
   curl http://localhost:8501
   ```

2. **Check file dependencies:**
   - Ensure `dadri.xlsx` exists in the project root
   - Verify all Python dependencies are installed

3. **Check browser console:**
   - Open Developer Tools (F12)
   - Look for iframe loading errors
   - Check network tab for failed requests

4. **Common fixes:**
   - Restart Streamlit: `Ctrl+C` then run `run_streamlit.bat` again
   - Clear browser cache
- Check firewall settings for port 8501

### Port Conflicts:
- If port 8501 is busy, update `run_streamlit.bat` and `Dashboard.tsx` to use a different port
- Make sure to update both the Streamlit command and the iframe src URL

## File Changes Made

### Updated Files:
1. **`src/components/Dashboard.tsx`**:
- Updated iframe src to `localhost:8501` (correct port)
   - Updated error messages and instructions
   - Changed dashboard title to "April Coal Cost Analysis Dashboard"

2. **`run_streamlit.bat`**:
- Confirmed port 8501 (correct port)

3. **`run_streamlit.sh`**:
- Confirmed port 8501 (correct port)

## Testing the Integration

1. Start all three services (Streamlit, Backend, Frontend)
2. Navigate to `http://localhost:3000`
3. Click the "Dashboard" button in the navigation
4. Verify the Streamlit dashboard loads within the iframe
5. Test the "Open in New Tab" button
6. Test the "Home" button to return to the main page

## Success Indicators

✅ **Dashboard loads successfully** - You should see the April Coal Cost Analysis dashboard embedded in the frontend

✅ **Interactive features work** - Charts, filters, and data should be interactive

✅ **Navigation works** - Home and "Open in New Tab" buttons function properly

✅ **Responsive design** - Dashboard adapts to different screen sizes

The integration is now complete! Users can seamlessly access the Streamlit dashboard directly from your React frontend.
