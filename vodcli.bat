@echo off
setlocal
set "DIR=%~dp0"
set "PYTHON=%DIR%.venv\Scripts\python.exe"
set "PIP=%DIR%.venv\Scripts\pip.exe"

if not exist "%PYTHON%" (
    echo [vodcli] Virtual environment not found. Creating...

    where py >nul 2>nul
    if errorlevel 1 (
        set "PY_CMD=python"
    ) else (
        set "PY_CMD=py -3.13"
    )

    %PY_CMD% -m venv "%DIR%.venv"
    if errorlevel 1 (
        echo [vodcli] Failed to create virtual environment.
        echo [vodcli] Make sure Python 3.13+ is installed.
        pause
        exit /b 1
    )
    echo [vodcli] Installing dependencies...
    "%PIP%" install rich
    if errorlevel 1 (
        echo [vodcli] Failed to install dependencies.
        pause
        exit /b 1
    )
    echo [vodcli] Setup complete.
)

"%PYTHON%" "%DIR%main.py" %*
