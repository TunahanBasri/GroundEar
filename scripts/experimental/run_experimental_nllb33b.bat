@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_experimental_nllb33b.ps1" %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [GroundEar] Hata kodu: %ERRORLEVEL%
    pause
)
