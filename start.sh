#!/bin/bash

echo "=========================================="
echo "Vector Chat Application Startup"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip."
    exit 1
fi

echo "✓ pip3 found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    
    if [ $? -eq 0 ]; then
        echo "✓ Virtual environment created"
    else
        echo "❌ Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

if [ $? -eq 0 ]; then
    echo "✓ Virtual environment activated"
else
    echo "❌ Failed to activate virtual environment"
    exit 1
fi

# Upgrade pip and install setuptools
echo ""
echo "Upgrading pip and installing build tools..."
pip install --upgrade pip setuptools wheel

# Install dependencies if requirements.txt exists
if [ -f "requirements.txt" ]; then
    echo ""
    echo "Installing Python dependencies in virtual environment..."
    pip install -r requirements.txt
    
    if [ $? -eq 0 ]; then
        echo "✓ Dependencies installed successfully"
    else
        echo "❌ Failed to install dependencies"
        deactivate
        exit 1
    fi
else
    echo "⚠️  requirements.txt not found"
fi

echo ""
echo "=========================================="
echo "Starting Flask Backend Server..."
echo "=========================================="
echo ""
echo "Backend will run on: http://localhost:5000"
echo "Virtual environment: $(pwd)/venv"
echo "Press Ctrl+C to stop the server"
echo ""

# Start the Flask server
python server.py

# Deactivate virtual environment on exit
deactivate

# Made with Bob
