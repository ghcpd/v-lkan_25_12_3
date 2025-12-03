@echo off
REM Multi-Annotator Conflict Detection System - Setup Script (Windows)
REM This script sets up the environment and runs the system

echo ==================================
echo Multi-Annotator Conflict Detection
echo Environment Setup (Windows)
echo ==================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.7 or higher from python.org
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Found Python version: %PYTHON_VERSION%
echo ✓ Python is installed
echo.

REM Install dependencies
echo Installing dependencies...
if exist requirements.txt (
    python -m pip install -r requirements.txt --quiet
    echo ✓ Dependencies installed
) else (
    echo ⚠ No requirements.txt found, skipping...
)
echo.

REM Check if input dataset exists
echo Checking input dataset...
if not exist tickets_label.jsonl (
    echo WARNING: tickets_label.jsonl not found in current directory
    echo Please ensure the input dataset is in the same directory as this script
    exit /b 1
)
echo ✓ Input dataset found
echo.

REM Run tests
echo ==================================
echo Running Test Suite
echo ==================================
echo.
python test_suite.py

if %errorlevel% neq 0 (
    echo.
    echo ✗ Some tests failed. Please review the test report.
    exit /b 1
)

echo.
echo ✓ All tests passed!
echo.

REM Run main processing
echo ==================================
echo Running Conflict Detection
echo ==================================
echo.
python main.py

if %errorlevel% neq 0 (
    echo.
    echo ✗ Processing failed. Please check the error messages above.
    exit /b 1
)

echo.
echo ✓ Processing completed successfully!
echo.
echo Output files:
echo   - conflict_analysis_results.jsonl  (all processed samples)
echo   - conflicts_only.jsonl             (conflict samples only)
echo   - summary_report.txt               (processing statistics)
echo   - test_report.txt                  (test execution results)
echo.

echo ==================================
echo Setup and execution complete!
echo ==================================
