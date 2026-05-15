@echo off
echo Starting SleepSync in headless mode...
echo.
echo The app will be available at: http://localhost:8501
echo.
echo You can open it manually in your preferred browser.
echo Press Ctrl+C to stop the server.
echo.
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
) else (
    set "PYTHON_EXE=C:\Users\hp\AppData\Local\Microsoft\WindowsApps\python3.13.exe"
)
start "" cmd /c ""%PYTHON_EXE%" -m streamlit run "%~dp0app.py" --server.headless false --server.address localhost --server.port 8501"
timeout /t 3 /nobreak >nul
start "" chrome http://localhost:8501
pause
