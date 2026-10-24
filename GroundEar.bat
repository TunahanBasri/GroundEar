@echo off
title GroundEar
cd /d "%~dp0"

if exist "%~dp0scripts\dev\run_windows.ps1" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\dev\run_windows.ps1" %*
) else if exist "%~dp0_runtime\python.exe" (
    "%~dp0_runtime\python.exe" "%~dp0src\main.py" %*
) else if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" "%~dp0src\main.py" %*
) else (
    python "%~dp0src\main.py" %*
)

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [GroundEar] Exit code: %ERRORLEVEL%
    pause
)
