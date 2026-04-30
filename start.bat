@echo off
echo ==========================================
echo Vector Chat Application Startup
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo √ Python found

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo X pip is not installed. Please install pip.
    pause
    exit /b 1
)

echo √ pip found

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo.
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo X Failed to create virtual environment
        pause
        exit /b 1
    )
    echo √ Virtual environment created
)

REM Activate virtual environment
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo X Failed to activate virtual environment
    pause
    exit /b 1
)
echo √ Virtual environment activated

REM Upgrade pip and install setuptools
echo.
echo Upgrading pip and installing build tools...
pip install --upgrade pip setuptools wheel

REM Install dependencies
if exist requirements.txt (
    echo.
    echo Installing Python dependencies in virtual environment...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo X Failed to install dependencies
        call venv\Scripts\deactivate.bat
        pause
        exit /b 1
    )
    echo √ Dependencies installed successfully
) else (
    echo ! requirements.txt not found
)

echo.
echo ==========================================
echo Starting Flask Backend Server...
echo ==========================================
echo.
echo Backend will run on: http://localhost:5000
echo Virtual environment: %CD%\venv
echo Press Ctrl+C to stop the server
echo.

REM Start the Flask server
python server.py

REM Deactivate virtual environment on exit
call venv\Scripts\deactivate.bat

pause

@REM Made with Bob
