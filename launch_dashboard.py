#!/usr/bin/env python3
"""
Auto-launch script for Coal Cost Dashboard
This script will automatically start the Streamlit dashboard
"""

import subprocess
import sys
import os
import webbrowser
import time
import threading
from pathlib import Path

def launch_coal_dashboard():
    """Launch the coal cost dashboard Streamlit app"""
    try:
        # Get the current directory
        current_dir = Path(__file__).parent
        dashboard_file = current_dir / "try.py"
        
        if not dashboard_file.exists():
            print("❌ Error: try.py not found!")
            return False
        
        print("🚀 Launching April Coal Cost Analysis...")
        print(f"📁 Dashboard file: {dashboard_file}")
        
        # Launch Streamlit app
        cmd = [
            sys.executable, "-m", "streamlit", "run", 
            str(dashboard_file),
            "--server.port", "8501",
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false"
        ]
        
        print(f"🔧 Command: {' '.join(cmd)}")
        
        # Start the Streamlit process
        process = subprocess.Popen(cmd, 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE,
                                 text=True)
        
        # Wait a moment for the server to start
        time.sleep(3)
        
        # Open browser automatically
        dashboard_url = "http://localhost:8501"
        print(f"🌐 Opening dashboard at: {dashboard_url}")
        webbrowser.open(dashboard_url)
        
        print("✅ Dashboard launched successfully!")
        print("📊 Dashboard URL: http://localhost:8501")
        print("🔄 Press Ctrl+C to stop the dashboard")
        
        # Keep the process running
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping dashboard...")
            process.terminate()
            process.wait()
            print("✅ Dashboard stopped.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error launching dashboard: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🏭 NTPC Coal Cost Dashboard Launcher")
    print("=" * 60)
    
    success = launch_coal_dashboard()
    
    if not success:
        print("\n❌ Failed to launch dashboard")
        print("💡 Make sure you have Streamlit installed:")
        print("   pip install streamlit")
        sys.exit(1)
