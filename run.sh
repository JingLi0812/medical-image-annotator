#!/bin/bash
# Medical Image Annotator - Linux/Mac Launch Script

echo "Starting Medical Image Annotator..."

cd "$(dirname "$0")"

# Check if venv exists
if [ ! -f "venv/bin/python" ]; then
    echo "Virtual environment not found. Please run setup first."
    echo "Run: python3 -m venv venv"
    echo "Then: venv/bin/pip install -r requirements.txt"
    exit 1
fi

# Activate venv and run
source venv/bin/activate
python main.py
