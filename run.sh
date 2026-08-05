#!/bin/bash

# QuizGen AI Startup Script

echo "======================================"
echo "   QuizGen AI - Starting Application"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/Update dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Check if Ollama is running
echo "Checking Ollama connection..."
if curl -s http://localhost:11434/api/generate > /dev/null 2>&1; then
    echo "✓ Ollama is running"
else
    echo "✗ Warning: Ollama is not running!"
    echo "  Please start Ollama with: ollama serve"
    echo "  And ensure llama3.2 is installed: ollama pull llama3.2"
    echo ""
fi

# Start the application
echo ""
echo "======================================"
echo "Starting Flask application..."
echo "Access the app at: http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo "======================================"
echo ""

python app.py
