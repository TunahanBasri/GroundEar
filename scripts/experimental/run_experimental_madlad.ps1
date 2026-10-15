[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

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
Write-Host "   GroundEar - Google MADLAD-400 3B INT8 Asenkron Ceviri Hatti" -ForegroundColor Green
Write-Host "   STT: Alibaba SenseVoice-Small ONNX (CPU 4 P-Core, 0 MB VRAM)" -ForegroundColor Yellow
Write-Host "   MT : Google MADLAD-400 3B INT8 (NVIDIA CUDA, ~3.5 GB VRAM)" -ForegroundColor Yellow
Write-Host "   Python: $pyExe" -ForegroundColor Gray
Write-Host "======================================================================" -ForegroundColor Cyan

if (-not $pyExe) {
    Write-Host "[HATA] Python sanal ortami bulunamadi!" -ForegroundColor Red
    pause
    exit 1
}

$env:PYTHONPATH = "$repoRoot\src"
& $pyExe "$repoRoot\src\groundear\experimental\pipeline_experimental.py" --mt madlad --vad-threshold 0.014 $args

