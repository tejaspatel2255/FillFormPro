@echo off
setlocal enabledelayedexpansion

echo =================================================================
echo             FormFill Pro - Offline Installation Wizard          
echo =================================================================
echo.

:: Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in system PATH.
    echo Please install Python 3.10 or higher and try again.
    pause
    exit /b 1
)

:: Create Virtual Environment
echo [INFO] Creating virtual environment (.venv)...
python -m venv .venv
if %errorlevel% neq 0 (
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b 1
)

:: Activate Virtual Environment
echo [INFO] Activating virtual environment...
call .venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate virtual environment.
    pause
    exit /b 1
)

:: Upgrade Pip
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

:: Install Requirements
echo [INFO] Installing required dependencies...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to install dependencies.
    echo.
    echo Note: If PyAudio fails to install, you may need Visual Studio Build Tools
    echo with "Desktop development with C++" workload installed for compilation.
    echo.
    pause
    exit /b 1
)

:: Create Directories
echo [INFO] Creating application directories...
if not exist "data\exports" mkdir "data\exports"
if not exist "data\receipts" mkdir "data\receipts"
if not exist "data\models" mkdir "data\models"
if not exist "data\schemas" mkdir "data\schemas"

echo.
echo =================================================================
echo          FormFill Pro Setup Completed Successfully!
echo =================================================================
echo.
echo To run the application:
echo   1. Activate virtual environment:  call .venv\Scripts\activate
echo   2. Start FormFill Pro:            python app.py
echo.
echo A 'run.bat' script has been created for you to run the app directly.
echo.

:: Create run.bat for convenience
(
echo @echo off
echo call .venv\Scripts\activate
echo python app.py
) > run.bat

pause
