@echo off
cd /d "%~dp0"
title Calculator launcher
echo Checking Python...
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3 and enable "Add Python to PATH".
  pause
  exit /b 1
)
echo Installing required package...
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Could not install dependencies. Check your internet connection and Python installation.
  pause
  exit /b 1
)
echo Starting calculator...
python app.py
if errorlevel 1 (
  echo The calculator stopped because of an error. Copy the error text above.
  pause
)
