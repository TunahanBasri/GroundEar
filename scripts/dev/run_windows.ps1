# GroundEar :: Windows Geliştirici Başlatıcı (PowerShell)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$Host.UI.RawUI.WindowTitle = "GroundEar - Canlı Altyazı ve Çeviri (Dev Modu)"
$env:HF_HUB_DISABLE_SYMLINKS_WARNING = "1"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$currentDir = (Get-Item "$scriptDir\..\..").FullName
if (-not (Test-Path "$currentDir\src\main.py")) {
    $currentDir = (Get-Item "$scriptDir\..").FullName
}
Set-Location $currentDir

# Python ortamını tespit et
$pyExe = $null

# 0. Bootstrapper izole Python (_runtime)
if (Test-Path "$currentDir\_runtime\python.exe") {
    $pyExe = "$currentDir\_runtime\python.exe"
}
# 1. Proje içindeki .venv veya venv
elseif (Test-Path "$currentDir\.venv\Scripts\python.exe") {
    $pyExe = "$currentDir\.venv\Scripts\python.exe"
} elseif (Test-Path "$currentDir\venv\Scripts\python.exe") {
    $pyExe = "$currentDir\venv\Scripts\python.exe"
}

# 2. Aktif Sanal Ortam ($env:VIRTUAL_ENV)
if (-not $pyExe -and $env:VIRTUAL_ENV -and (Test-Path "$env:VIRTUAL_ENV\Scripts\python.exe")) {
    $pyExe = "$env:VIRTUAL_ENV\Scripts\python.exe"
}

# 4. Sistem Python
if (-not $pyExe) {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) {
        $pyExe = $cmd.Source
    }
}

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   GroundEar - %100 Yerel ve Çevrimdışı Altyazı Çevirici" -ForegroundColor Cyan
Write-Host "   Kullanılan Python: $pyExe" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

if (-not $pyExe) {
    Write-Host "[HATA] Uygun Python ortamı bulunamadı!" -ForegroundColor Red
    Write-Host "Lütfen Python 3.10-3.12 kurun veya .venv ortamını aktif edin." -ForegroundColor Yellow
    Read-Host "Pencereyi kapatmak için Enter tuşuna basın..."
    exit 1
}

try {
    & $pyExe "$currentDir\src\main.py" $args
    if ($LASTEXITCODE -ne 0 -and $null -ne $LASTEXITCODE) {
        Write-Host ""
        Write-Host "[GroundEar] Program hata koduyla kapandı: $LASTEXITCODE" -ForegroundColor Yellow
        Read-Host "Pencereyi kapatmak için Enter tuşuna basın..."
    }
} catch {
    Write-Host ""
    Write-Host "[HATA] Başlatma sırasında bir hata oluştu: $_" -ForegroundColor Red
    Read-Host "Pencereyi kapatmak için Enter tuşuna basın..."
    exit 1
}
