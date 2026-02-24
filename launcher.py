"""
Launcher for the Board Dashboard - starts Streamlit and opens browser.
This will be run as the entry point when the EXE starts.
"""

import os
import sys
import time
import webbrowser
import subprocess
from pathlib import Path

def main():
    """Launch the Streamlit app and open browser."""
    
    # Get the application directory
    if getattr(sys, 'frozen', False):
        # Running as compiled exe
        app_dir = sys._MEIPASS
    else:
        # Running as script
        app_dir = Path(__file__).parent
    
    os.chdir(app_dir)
    
    # Start Streamlit server
    print("Starting Board of Directors Dashboard...")
    print("Opening browser in 3 seconds...")
    
    # Run streamlit in a separate process
    streamlit_process = subprocess.Popen([
        sys.executable, "-m", "streamlit", "run",
        str(Path(app_dir) / "app.py"),
        "--logger.level=warning",
        "--client.showErrorDetails=false",
        "--client.toolbarMode=minimal"
    ])
    
    # Wait for server to start
    time.sleep(3)
    
    # Open browser to localhost:8501
    webbrowser.open("http://localhost:8501")
    
    # Keep process running
    try:
        streamlit_process.wait()
    except KeyboardInterrupt:
        print("\nClosing dashboard...")
        streamlit_process.terminate()
        streamlit_process.wait()

if __name__ == "__main__":
    main()
