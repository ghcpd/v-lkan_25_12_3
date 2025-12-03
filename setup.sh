#!/bin/bash
# Setup script for Multi-Annotator Conflict Detection System

set -e

echo "============================================"
echo "Multi-Annotator Conflict Detection Setup"
echo "============================================"

# Check Python version
echo "Checking Python installation..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python version: $python_version"

# Create virtual environment if needed
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "============================================"
echo "Setup Complete!"
echo "============================================"
echo ""
echo "Quick Start:"
echo "  1. Activate virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Run tests:"
echo "     python test_conflict_detector.py"
echo ""
echo "  3. Process dataset:"
echo "     python process_dataset.py --input tickets_label.jsonl --output results/"
echo ""
echo "For more information, see README.md"
