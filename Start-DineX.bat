@echo off
setlocal
cd /d "%~dp0"

echo.
echo DineX Universal
echo.

if not exist ".venv\Scripts\python.exe" goto prepare_env
".venv\Scripts\python.exe" -c "import sys, pip; sys.exit(sys.version_info[:2] != (3, 14))" >nul 2>&1
if not errorlevel 1 goto dependencies

:prepare_env
echo Preparing the private DineX Python environment...
py -3.14 --version >nul 2>&1
if errorlevel 1 goto try_python
py -3.14 -m venv ".venv"
if errorlevel 1 goto failed
goto dependencies

:try_python
python -c "import sys; sys.exit(sys.version_info[:2] != (3, 14))" >nul 2>&1
if errorlevel 1 goto missing_python
python -m venv ".venv"
if errorlevel 1 goto failed

:dependencies
echo Checking DineX dependencies...
".venv\Scripts\python.exe" -m pip --disable-pip-version-check install -r requirements.txt
if errorlevel 1 goto failed

echo Preparing the DineX database...
".venv\Scripts\python.exe" -m dinex init
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m dinex bootstrap
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m dinex demo --if-empty
if errorlevel 1 goto failed

echo.
echo Keep this window open while using DineX. Press Ctrl+C to stop.
".venv\Scripts\python.exe" -m dinex serve --host 0.0.0.0 --port 8000 --open-browser
if errorlevel 1 goto failed
exit /b 0

:missing_python
echo Could not start Python 3.14 using py or python.
echo Install Python 3.14 from https://www.python.org/downloads/windows/ and reopen DineX.
:failed
echo.
echo DineX could not start. Read the message above.
pause
exit /b 1
