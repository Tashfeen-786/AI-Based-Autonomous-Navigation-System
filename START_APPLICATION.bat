@echo off
setlocal
cd /d "%~dp0"
echo =============================================================
echo   AI-Based Autonomous Navigation System
echo   Developed by Mohammad Tashfeen
echo =============================================================
set "PYTHON_CMD="
where py >nul 2>nul
if %errorlevel%==0 (
  py -3.12 --version >nul 2>nul
  if not errorlevel 1 set "PYTHON_CMD=py -3.12"
)
if not defined PYTHON_CMD (
  where python >nul 2>nul
  if errorlevel 1 (
    echo ERROR: Python 3.12 or a compatible Python 3 installation was not found.
    echo Install Python 3.12 from python.org, enable the Python launcher, and retry.
    pause
    exit /b 1
  )
  set "PYTHON_CMD=python"
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating the isolated project environment...
  %PYTHON_CMD% -m venv .venv
  if errorlevel 1 (
    echo ERROR: Could not create .venv. Check the Python installation and folder permissions.
    pause
    exit /b 1
  )
)
if not exist ".venv\Scripts\python.exe" (
  echo ERROR: The virtual-environment Python executable was not created.
  pause
  exit /b 1
)
echo Starting local web application at http://127.0.0.1:8000
echo Guest access is available. Press Ctrl+C in this window to stop the server.
".venv\Scripts\python.exe" src\server.py
if errorlevel 1 (
  echo.
  echo The application exited with an error. Review the message above.
  pause
)
endlocal
