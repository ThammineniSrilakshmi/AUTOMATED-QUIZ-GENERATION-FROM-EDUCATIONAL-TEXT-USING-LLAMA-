@echo off
REM QuizGen AI Startup Script for Windows

echo ======================================
echo    QuizGen AI - Starting Application
echo ======================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/Update dependencies
echo Installing dependencies...
pip install -q -r requirements.txt

REM Check if Ollama is running
echo Checking Ollama connection...
curl -s http://localhost:11434/api/generate >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Ollama is running
) else (
    echo [WARNING] Ollama is not running!
    echo   Please start Ollama and ensure llama3.2 is installed
    echo   Download Ollama from: https://ollama.ai
    echo   Then run: ollama pull llama3.2
    echo.
)

REM Start the application
echo.
echo ======================================
echo Starting Flask application...
echo Access the app at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo ======================================
echo.

python app.py

pause
