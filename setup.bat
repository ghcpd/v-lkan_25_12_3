@echo off
setlocal

set "PYTHON=%PYTHON%"
if "%PYTHON%"=="" set "PYTHON=python"
set "VENV_DIR=%VENV_DIR%"
if "%VENV_DIR%"=="" set "VENV_DIR=.venv"

"%PYTHON%" -m venv "%VENV_DIR%"
call "%VENV_DIR%\Scripts\activate"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
echo Virtual env created at %VENV_DIR% and dependencies installed.

endlocal
@echo off
setlocal
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e . -r requirements.txt
endlocal
