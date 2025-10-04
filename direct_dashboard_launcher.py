#!/usr/bin/env python3
"""
Direct Dashboard Launcher
This script directly launches the coal cost dashboard and opens it in the browser
"""

import subprocess
import sys
import os
import webbrowser
import time
import threading
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check if try.py exists
    dashboard_file = Path("try.py")
    if not dashboard_file.exists():
        print("❌ Error: try.py not found!")
        print("   Make sure you're in the correct directory.")
        return False
    
    # Check if Streamlit is installed
    try:
        import streamlit
        print(f"✅ Streamlit version: {streamlit.__version__}")
    except ImportError:
        print("❌ Error: Streamlit not installed!")
        print("   Install with: pip install streamlit")
        return False
    
    print("✅ All requirements met!")
    return True

def launch_dashboard():
    """Launch the coal cost dashboard"""
    print("🚀 Launching Coal Cost Dashboard...")
    
    try:
        # Launch Streamlit app
        cmd = [
            sys.executable, "-m", "streamlit", "run", 
            "try.py",
            "--server.port", "8501",
            "--server.headless", "false",  # Allow browser to open
            "--browser.gatherUsageStats", "false"
        ]
        
        print(f"🔧 Command: {' '.join(cmd)}")
        print("🌐 Dashboard will open at: http://localhost:8501")
        print("🔄 Press Ctrl+C to stop the dashboard")
        
        # Start the Streamlit process
        process = subprocess.Popen(cmd)
        
        # Wait for the process to complete
        process.wait()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping dashboard...")
        process.terminate()
        process.wait()
        print("✅ Dashboard stopped.")
    except Exception as e:
        print(f"❌ Error launching dashboard: {e}")
        return False
    
    return True

def main():
    print("=" * 60)
    print("🏭 NTPC April Coal Cost Analysis - Direct Launcher")
    print("=" * 60)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements not met. Please fix the issues above.")
        input("Press Enter to exit...")
        return
    
    # Launch dashboard
    success = launch_dashboard()
    
    if not success:
        print("\n❌ Failed to launch dashboard")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()
