#!/bin/bash

# Multi-Annotator Conflict Detection System - Setup Script
# This script sets up the environment and runs the system

set -e

echo "=================================="
echo "Multi-Annotator Conflict Detection"
echo "Environment Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "Found Python version: $PYTHON_VERSION"

# Check if version is 3.7 or higher
MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$MAJOR" -lt 3 ] || ([ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 7 ]); then
    echo "ERROR: Python 3.7 or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "✓ Python version is compatible"
echo ""

# Install dependencies (none required for this project, but keeping for future)
echo "Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt --quiet
    echo "✓ Dependencies installed"
else
    echo "⚠ No requirements.txt found, skipping..."
fi
echo ""

# Check if input dataset exists
echo "Checking input dataset..."
if [ ! -f "tickets_label.jsonl" ]; then
    echo "WARNING: tickets_label.jsonl not found in current directory"
    echo "Please ensure the input dataset is in the same directory as this script"
    exit 1
fi
echo "✓ Input dataset found"
echo ""

# Run tests
echo "=================================="
echo "Running Test Suite"
echo "=================================="
echo ""
python3 test_suite.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ All tests passed!"
    echo ""
else
    echo ""
    echo "✗ Some tests failed. Please review the test report."
    exit 1
fi

# Run main processing
echo "=================================="
echo "Running Conflict Detection"
echo "=================================="
echo ""
python3 main.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Processing completed successfully!"
    echo ""
    echo "Output files:"
    echo "  - conflict_analysis_results.jsonl  (all processed samples)"
    echo "  - conflicts_only.jsonl             (conflict samples only)"
    echo "  - summary_report.txt               (processing statistics)"
    echo "  - test_report.txt                  (test execution results)"
    echo ""
else
    echo ""
    echo "✗ Processing failed. Please check the error messages above."
    exit 1
fi

echo "=================================="
echo "Setup and execution complete!"
echo "=================================="
