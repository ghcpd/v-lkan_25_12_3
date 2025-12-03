@echo off
REM Windows helper to run tests
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pytest -q --junitxml=pytest-report.xml

echo Tests complete. Report written to pytest-report.xml
