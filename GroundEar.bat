@echo off
title GroundEar
cd /d "%~dp0"

REM ── Öncelik 1: GroundEar Bootstrapper EXE ──
if exist "%~dp0GroundEar.exe" (
    start "" "%~dp0GroundEar.exe" %*
    exit /b 0
)

REM ── Öncelik 3: dist/ klasöründeki derlenmiş EXE ──
if exist "%~dp0dist\GroundEar.exe" (
    start "" "%~dp0dist\GroundEar.exe" %*
    exit /b 0
)

REM ── Öncelik 4: Doğrudan yerel sanal ortamdan başlat ──
if exist "%~dp0.venv\Scripts\python.exe" (
    start "" "%~dp0.venv\Scripts\python.exe" "%~dp0src\main.py" %*
    exit /b 0
)

REM ── Öncelik 5: PowerShell ile kaynak koddan başlat (Geliştiriciler) ──
echo [GroundEar] EXE bulunamadi. Kaynak kod uzerinden baslatiliyor...
if exist "%~dp0scripts\dev\run_windows.ps1" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\dev\run_windows.ps1" %*
) else if exist "%~dp0run_windows.ps1" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_windows.ps1" %*
) else (
    echo [GroundEar] Baslatici bulunamadi!
)
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [GroundEar] Hata kodu: %ERRORLEVEL%
    pause
)
