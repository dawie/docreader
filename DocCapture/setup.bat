@echo off
REM Setup script for DocCapture application (Windows)

echo ========================================
echo AI Document Capture - Setup Script
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    py --version >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Python is not installed or not in PATH
        echo Please install Python 3.11+ from https://www.python.org/
        pause
        exit /b 1
    )
    set PYTHON_CMD=py
) else (
    set PYTHON_CMD=python
)

echo [1/6] Python found
%PYTHON_CMD% --version

REM Create virtual environment
echo.
echo [2/6] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists
) else (
    %PYTHON_CMD% -m venv venv
    echo Virtual environment created
)

REM Activate virtual environment
echo.
echo [3/6] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo [4/6] Installing dependencies...
pip install -r requirements.txt

REM Check for .env file
echo.
echo [5/6] Checking environment configuration...
if exist .env (
    echo .env file found
) else (
    echo Creating .env file from template...
    copy .env.example .env
    echo.
    echo [IMPORTANT] Please edit .env file and add your API key:
    echo - For Gemini: https://makersuite.google.com/app/apikey
    echo - For OpenAI: https://platform.openai.com/api-keys
    echo.
)

REM Run migrations
echo.
echo [6/6] Running Django migrations...
python manage.py migrate

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki
echo 2. Edit .env file and add your API key
echo 3. Run validation: python test_setup.py
echo 4. Start server: python manage.py runserver
echo 5. Open browser: http://localhost:8000
echo.
echo For detailed instructions, see QUICKSTART.md
echo.
pause
