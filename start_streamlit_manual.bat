@echo off
echo Starting Streamlit Dashboard manually...
echo.
echo This will start the Streamlit dashboard on port 8501
echo You can then access it at: http://localhost:8501
echo.
echo Press Ctrl+C to stop the dashboard
echo.

streamlit run try.py --server.port 8501 --server.headless false --browser.gatherUsageStats false

pause
