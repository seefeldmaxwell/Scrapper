#!/bin/bash

echo "=========================================="
echo "Business Data Scraper - Web Application"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    ./setup.sh
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import flask" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Start the web application
echo ""
echo "=========================================="
echo "Starting web application..."
echo "Open http://localhost:5000 in your browser"
echo "Press Ctrl+C to stop"
echo "=========================================="
echo ""

python app.py
