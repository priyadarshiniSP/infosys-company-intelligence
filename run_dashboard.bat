@echo off
cd /d "%~dp0"
"C:\Users\PriyaBackup\company-intelligence\venv\Scripts\python.exe" -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8502 --browser.gatherUsageStats false
