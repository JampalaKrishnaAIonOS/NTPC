# 🚀 Coal Cost Dashboard Auto-Launch Setup

## Overview
This setup allows you to automatically launch and embed the `coal_cost_dashboard.py` Streamlit app when you click a button in your web interface.

## 📁 Files Created

1. **`launch_dashboard.py`** - Python script to launch the dashboard
2. **`dashboard_launcher.html`** - Web interface for launching the dashboard
3. **`start_dashboard.bat`** - Windows batch file for easy launching
4. **Updated `server.py`** - Added dashboard endpoints

## 🎯 How to Use

### Option 1: Direct Python Launch
```bash
python launch_dashboard.py
```
This will:
- Start the Streamlit dashboard on port 8501
- Automatically open your browser
- Show the dashboard at `http://localhost:8501`

### Option 2: Web Interface Launch
1. Start your server: `python server.py`
2. Open: `http://localhost:8000/dashboard`
3. Click "🚀 Launch Dashboard" button
4. The dashboard will automatically embed in the page

### Option 3: Windows Batch File
Double-click `start_dashboard.bat` to launch the dashboard automatically.

## 🔧 Technical Details

### Server Endpoints Added
- `POST /launch-dashboard` - Launches the Streamlit app
- `GET /dashboard` - Serves the launcher HTML page

### Port Configuration
- **Main Server**: `http://localhost:8000`
- **Streamlit Dashboard**: `http://localhost:8501`
- **React Frontend**: `http://localhost:3000` (if running)

### Auto-Embedding
The HTML page includes an iframe that automatically loads the Streamlit app once launched.

## 🎨 Features

### Dashboard Launcher Page
- **Beautiful UI**: Modern gradient design with NTPC branding
- **Status Indicators**: Shows "AI Active" and "Live Data" status
- **Auto-Launch**: One-click dashboard launching
- **Embedded View**: Dashboard loads directly in the page
- **Error Handling**: Shows helpful error messages if launch fails

### Auto-Launch Script
- **Background Process**: Runs Streamlit in background
- **Auto-Browser**: Opens browser automatically
- **Error Handling**: Graceful error handling and user feedback
- **Port Management**: Uses port 8501 to avoid conflicts

## 🚀 Quick Start

1. **Make sure your server is running**:
   ```bash
   python server.py
   ```

2. **Open the dashboard launcher**:
   - Go to: `http://localhost:8000/dashboard`
   - Click "🚀 Launch Dashboard"
   - Wait for the dashboard to load

3. **Alternative - Direct launch**:
   ```bash
   python launch_dashboard.py
   ```

## 🔍 Troubleshooting

### If Dashboard Won't Launch
1. Check if `coal_cost_dashboard.py` exists
2. Make sure Streamlit is installed: `pip install streamlit`
3. Check if port 8501 is available
4. Look for error messages in the console

### If Embedding Doesn't Work
1. Check browser console for errors
2. Make sure both servers are running
3. Try accessing `http://localhost:8501` directly

### Port Conflicts
- Main server: 8000
- Streamlit dashboard: 8501
- React frontend: 3000
- If ports are busy, change them in the respective files

## 📊 Dashboard Features

Your `coal_cost_dashboard.py` includes:
- **Cost Analysis**: Interactive cost breakdowns
- **Trend Analysis**: Time-series visualizations
- **Vendor Analysis**: Vendor performance metrics
- **Anomaly Detection**: AI-powered cost anomaly detection
- **Benchmarking**: Cost comparison with industry standards

## 🎯 Integration with React Frontend

To integrate with your React frontend:

1. **Add a Dashboard Button**:
   ```jsx
   <button onClick={() => window.open('http://localhost:8000/dashboard', '_blank')}>
     📊 Open Coal Cost Dashboard
   </button>
   ```

2. **Embed in React Component**:
   ```jsx
   <iframe 
     src="http://localhost:8501" 
     width="100%" 
     height="800px"
     frameBorder="0"
   />
   ```

## ✅ Success Indicators

When everything works correctly, you should see:
- ✅ Dashboard launcher page loads
- ✅ "Launch Dashboard" button works
- ✅ Streamlit app starts on port 8501
- ✅ Dashboard embeds in the page
- ✅ All visualizations and data load properly

## 🎉 Ready to Use!

Your coal cost dashboard is now set up for automatic launching and embedding. Just click the button and enjoy your interactive data analysis dashboard!