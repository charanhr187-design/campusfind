@echo off
cd /d "%~dp0"
python -m pip install flask==3.1.3 || (echo Setup failed. Check Python is installed and on PATH, and you are online. & pause & exit /b)
set /p REVIEW_KEY=Choose a reviewer key:
start "" /min cmd /c "timeout /t 4 >nul & start http://127.0.0.1:5000"
python app.py
pause
