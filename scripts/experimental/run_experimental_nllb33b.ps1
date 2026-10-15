# GroundEar :: NLLB-200 3.3B Ultra Hibrit Baslatici (PowerShell)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$Host.UI.RawUI.WindowTitle = "GroundEar - SenseVoice CPU + NLLB 3.3B Ultra GPU"
$env:HF_HUB_DISABLE_SYMLINKS_WARNING = "1"
$env:PYTHONUNBUFFERED = "1"

$currentDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$repoRoot = Split-Path (Split-Path $currentDir -Parent) -Parent
Set-Location $repoRoot

# Python ortamını tespit et
$pyExe = $null

if (Test-Path "$repoRoot\.venv\Scripts\python.exe") {
    $pyExe = "$repoRoot\.venv\Scripts\python.exe"
} elseif (Test-Path "$repoRoot\venv\Scripts\python.exe") {
    $pyExe = "$repoRoot\venv\Scripts\python.exe"
} elseif ($env:VIRTUAL_ENV -and (Test-Path "$env:VIRTUAL_ENV\Scripts\python.exe")) {
    $pyExe = "$env:VIRTUAL_ENV\Scripts\python.exe"
} else {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) {
        $pyExe = $cmd.Source
    }
}

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   GroundEar - Ultra Kalite Hibrit Ceviri Hatti" -ForegroundColor Cyan
Write-Host "   STT: Alibaba SenseVoice-Small ONNX (CPU 4 P-Core, 0 MB VRAM)" -ForegroundColor Green
Write-Host "   MT : Meta NLLB-200 3.3B INT8 Ultra (NVIDIA CUDA, ~3.1 GB VRAM)" -ForegroundColor Green
Write-Host "   Python: $pyExe" -ForegroundColor Yellow
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

if (-not $pyExe) {
    Write-Host "[HATA] Python sanal ortami bulunamadi!" -ForegroundColor Red
    pause
    exit 1
}

$env:PYTHONPATH = "$repoRoot\src"
& $pyExe "$repoRoot\src\groundear\experimental\pipeline_experimental.py" --mt nllb --nllb-size 3.3b $args

