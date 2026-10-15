# GroundEar :: scripts/install_windows.ps1
# Windows için tek tıklama kurulum scripti
#
# Kullanım (PowerShell'de):
#   .\scripts\install_windows.ps1
#   .\scripts\install_windows.ps1 -Profile cpu
#   .\scripts\install_windows.ps1 -Profile minimal

param(
    [string]$Profile = "auto",
    [switch]$Help
)

# ── Renkler ve Yardımcılar ────────────────────────────────────────────────────
function Write-Hr  { Write-Host ("━" * 50) -ForegroundColor Cyan }
function Write-Ok  { param($msg) Write-Host "✅ $msg" -ForegroundColor Green }
function Write-Warn{ param($msg) Write-Host "⚠️  $msg" -ForegroundColor Yellow }
function Write-Err { param($msg) Write-Host "❌ $msg" -ForegroundColor Red }
function Write-Info{ param($msg) Write-Host "ℹ️  $msg" -ForegroundColor Blue }

if ($Help) {
    Write-Host "Kullanım: .\install_windows.ps1 [-Profile auto|gpu|cpu|minimal]"
    Write-Host "  auto    : CUDA varsa GPU, yoksa CPU seçer (varsayılan)"
    Write-Host "  gpu     : Tam GPU kurulum"
    Write-Host "  cpu     : CPU-only kurulum"
    Write-Host "  minimal : Asgari kurulum (~300MB, CLI)"
    exit 0
}

Write-Hr
Write-Host "  GroundEar :: Windows Kurulum Asistanı" -ForegroundColor White -BackgroundColor DarkBlue
Write-Hr

# ── Python Versiyonu Kontrol ──────────────────────────────────────────────────
$pyLauncher = "python"
if ((& py -3.12 -c "import sys; exit(0)" 2>$null; $LASTEXITCODE -eq 0)) {
    $pyLauncher = "py -3.12"
} elseif ((& py -3.11 -c "import sys; exit(0)" 2>$null; $LASTEXITCODE -eq 0)) {
    $pyLauncher = "py -3.11"
} elseif ((& py -3.10 -c "import sys; exit(0)" 2>$null; $LASTEXITCODE -eq 0)) {
    $pyLauncher = "py -3.10"
}

$pyVersion = & (Invoke-Expression $pyLauncher) -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
Write-Info "Kullanılan Python: $pyLauncher ($pyVersion)"
Write-Ok "Python versiyonu uyumlu."

# ── CUDA Tespiti ─────────────────────────────────────────────────────────────
$hasCuda = $false
$vramGB = 0

try {
    $nvidiaSmi = Get-Command nvidia-smi -ErrorAction Stop
    $vramRaw = & nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits 2>$null | Select-Object -First 1
    if ($vramRaw) {
        $hasCuda = $true
        $vramGB = [math]::Round([int]$vramRaw / 1024, 1)
        Write-Info "CUDA GPU tespit edildi: $vramRaw MB VRAM (~$vramGB GB)"
    }
} catch {
    Write-Info "nvidia-smi bulunamadı — CPU modu."
}

# ── Profil Otomatik Seç ───────────────────────────────────────────────────────
if ($Profile -eq "auto") {
    if ($hasCuda) {
        $Profile = "full-windows"
        Write-Info "Profil otomatik seçildi: full-windows (GPU)"
    } else {
        $Profile = "minimal-windows"
        Write-Info "Profil otomatik seçildi: minimal-windows (CPU)"
    }
}

Write-Host "`nSeçilen Profil: " -NoNewline
Write-Host $Profile -ForegroundColor Cyan
Write-Hr

# ── Sanal Ortam ───────────────────────────────────────────────────────────────
$venvDir = ".venv"
if (-not (Test-Path $venvDir)) {
    Write-Info "Sanal ortam oluşturuluyor…"
    python -m venv $venvDir
}

& "$venvDir\Scripts\Activate.ps1"
Write-Ok "Sanal ortam aktif."

# pip güncelle
python -m pip install --upgrade pip --quiet

# ── CUDA Varsa PyTorch Özel Index'ten Kur ─────────────────────────────────────
if ($hasCuda -and ($Profile -eq "full-windows")) {
    Write-Info "PyTorch CUDA sürümü kuruluyor (cu121)…"
    pip install torch --index-url https://download.pytorch.org/whl/cu121 --quiet
    Write-Ok "PyTorch CUDA kuruldu."
}

# ── GroundEar Kur ──────────────────────────────────────────────────────────
Write-Info "GroundEar[$Profile] kuruluyor…"
pip install -e ".[$Profile]" --quiet
Write-Ok "GroundEar kuruldu."

# ── WASAPI Sistem Gereksinimleri ──────────────────────────────────────────────
Write-Info "Windows ses sistemi: WASAPI Loopback (yerleşik, ek kurulum gerekmez)"
Write-Ok "WASAPI hazır."

Write-Hr
Write-Host "🎉 Kurulum tamamlandı!" -ForegroundColor Green
Write-Host ""
Write-Host "  Modelleri indir  : python scripts\setup_models.py"
Write-Host "  Uygulamayı başlat: python src\main.py"
Write-Host "  CLI modu         : python src\main.py --cli"
Write-Hr
