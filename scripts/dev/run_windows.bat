@echo off
set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR%..\..
cd /d "%PROJECT_ROOT%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%run_windows.ps1" %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [GroundEar] Hata kodu: %ERRORLEVEL%
    pause
)
