@echo off
REM Simple setup script for Windows (cmd.exe)
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt

echo Setup complete. Activate the virtualenv with `venv\Scripts\activate`. To run tests: `pytest`