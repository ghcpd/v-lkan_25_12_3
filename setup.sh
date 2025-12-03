@echo off
REM Create virtual environment and install requirements (Windows cmd)
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

echo Setup complete. Activate the venv with:
echo .venv\Scripts\activate
