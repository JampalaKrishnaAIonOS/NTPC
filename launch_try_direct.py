#!/usr/bin/env python3
"""
Direct launcher for try.py - bypasses all server complications
"""

import subprocess
import sys
import os
import webbrowser
import time
from pathlib import Path

def launch_try_direct():
    """Launch try.py directly without any server complications"""
    print("🚀 Launching try.py directly...")
    
    # Check if try.py exists
    if not Path("try.py").exists():
        print("❌ Error: try.py not found!")
        return False
    
    # Check if dadri.xlsx exists
    if not Path("dadri.xlsx").exists():
        print("❌ Error: dadri.xlsx not found! (Required by try.py)")
        return False
    
    print("✅ Files found!")
    print("🌐 Launching try.py on port 8503...")
    print("🔄 This will open your browser automatically")
    print("🛑 Press Ctrl+C to stop")
    
    try:
        # Launch Streamlit with try.py on a different port to avoid conflicts
        cmd = [
            sys.executable, "-m", "streamlit", "run", 
            "try.py",
            "--server.port", "8503",
            "--server.headless", "false",
            "--browser.gatherUsageStats", "false"
        ]
        
        print(f"🔧 Command: {' '.join(cmd)}")
        
        # Start the process
        process = subprocess.Popen(cmd)
        
        # Wait for it to complete
        process.wait()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping try.py dashboard...")
        process.terminate()
        process.wait()
        print("✅ Dashboard stopped.")
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("🏭 NTPC April Coal Cost Analysis - Direct Launch")
    print("=" * 60)
    
    success = launch_try_direct()
    
    if not success:
        print("\n❌ Failed to launch try.py")
        input("Press Enter to exit...")
