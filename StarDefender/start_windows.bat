@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
    set "PYTHON=python"
) else (
    set "PYTHON=py"
)
%PYTHON% -m pip install -r requirements.txt
if errorlevel 1 (
    echo Installation failed. Check Python and network connection.
    pause
    exit /b 1
)
%PYTHON% main.py
if errorlevel 1 pause
