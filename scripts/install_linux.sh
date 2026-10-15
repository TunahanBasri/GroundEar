#!/bin/bash
# GroundEar :: scripts/install_linux.sh
# Linux için tek satır kurulum scripti
#
# Kullanım:
#   bash install_linux.sh           → Tam GPU kurulum (otomatik tespit)
#   bash install_linux.sh --cpu     → CPU-only kurulum
#   bash install_linux.sh --minimal → Asgari kurulum (CLI, CPU, GPU yok)

set -e

# ── Renkler ──────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
BLUE='\033[0;34m'; CYAN='\033[0;36m'; BOLD='\033[1m'; NC='\033[0m'

hr() { echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"; }
ok() { echo -e "${GREEN}✅ $1${NC}"; }
warn() { echo -e "${YELLOW}⚠️  $1${NC}"; }
err() { echo -e "${RED}❌ $1${NC}"; }
info() { echo -e "${BLUE}ℹ️  $1${NC}"; }

hr
echo -e "${BOLD}  GroundEar :: Linux Kurulum Asistanı${NC}"
hr

# ── Argüman Ayrıştır ─────────────────────────────────────────────────────────
PROFILE="auto"
for arg in "$@"; do
    case $arg in
        --cpu)     PROFILE="minimal-linux" ;;
        --minimal) PROFILE="minimal-linux" ;;
        --gpu)     PROFILE="full-linux" ;;
        --help|-h)
            echo "Kullanım: bash install_linux.sh [--cpu|--gpu|--minimal]"
            echo "  --gpu      : Tam GPU kurulum (varsayılan, CUDA varsa)"
            echo "  --cpu      : CPU-only kurulum"
            echo "  --minimal  : Asgari kurulum (CLI, ONNX, ~300MB)"
            exit 0 ;;
    esac
done

# ── Python Versiyonu Kontrol ──────────────────────────────────────────────────
PYTHON=$(which python3 2>/dev/null || which python 2>/dev/null)
if [ -z "$PYTHON" ]; then
    err "Python 3.10+ bulunamadı. Kurun: sudo apt install python3 python3-pip"
    exit 1
fi

PY_VERSION=$($PYTHON -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
info "Python: $PY_VERSION ($PYTHON)"

if $PYTHON -c "import sys; exit(0 if sys.version_info >= (3,10) else 1)"; then
    ok "Python versiyonu uyumlu."
else
    err "Python 3.10+ gerekli. Mevcut: $PY_VERSION"
    exit 1
fi

# ── CUDA Tespiti ─────────────────────────────────────────────────────────────
HAS_CUDA=false
if command -v nvidia-smi &>/dev/null; then
    VRAM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits 2>/dev/null | head -1)
    if [ -n "$VRAM" ]; then
        HAS_CUDA=true
        VRAM_GB=$(echo "scale=1; $VRAM / 1024" | bc 2>/dev/null || echo "$VRAM MB")
        info "CUDA GPU tespit edildi: ${VRAM} MB VRAM"
    fi
fi

# ── Profil Otomatik Seç ───────────────────────────────────────────────────────
if [ "$PROFILE" = "auto" ]; then
    if $HAS_CUDA; then
        PROFILE="full-linux"
        info "Profil otomatik seçildi: full-linux (GPU)"
    else
        PROFILE="minimal-linux"
        info "Profil otomatik seçildi: minimal-linux (CPU)"
    fi
fi

echo -e "\n${BOLD}Seçilen Profil: ${CYAN}$PROFILE${NC}"
hr

# ── Sanal Ortam ───────────────────────────────────────────────────────────────
VENV_DIR=".venv"
if [ ! -d "$VENV_DIR" ]; then
    info "Sanal ortam oluşturuluyor: $VENV_DIR"
    $PYTHON -m venv "$VENV_DIR"
fi
source "$VENV_DIR/bin/activate"
ok "Sanal ortam aktif."

# ── pip Güncelle ─────────────────────────────────────────────────────────────
pip install --upgrade pip --quiet

# ── CUDA Varsa PyTorch Özel Index'ten Kur ─────────────────────────────────────
if $HAS_CUDA && [ "$PROFILE" = "full-linux" ]; then
    info "PyTorch CUDA sürümü kuruluyor (cu121)…"
    pip install torch --index-url https://download.pytorch.org/whl/cu121 --quiet
    ok "PyTorch CUDA kuruldu."
fi

# ── GroundEar Kur ──────────────────────────────────────────────────────────
info "GroundEar[$PROFILE] kuruluyor…"
pip install -e ".[$PROFILE]" --quiet
ok "GroundEar kuruldu."

# ── Ses Sistemi Bağımlılıkları ────────────────────────────────────────────────
info "Sistem ses kütüphaneleri kontrol ediliyor…"

# PortAudio (sounddevice için)
if ! ldconfig -p 2>/dev/null | grep -q portaudio; then
    warn "PortAudio bulunamadı. Kurmak için:"
    echo "  Ubuntu/Debian : sudo apt install libportaudio2"
    echo "  Arch/CachyOS  : sudo pacman -S portaudio"
    echo "  Fedora        : sudo dnf install portaudio"
fi

# PipeWire kontrolü
if command -v pw-cli &>/dev/null; then
    ok "PipeWire tespit edildi."
elif command -v pactl &>/dev/null; then
    ok "PulseAudio tespit edildi."
else
    warn "PipeWire/PulseAudio bulunamadı. ALSA loopback kullanılacak."
fi

hr
echo -e "${GREEN}${BOLD}🎉 Kurulum tamamlandı!${NC}"
echo ""
echo "  Modelleri indir  : python scripts/setup_models.py"
echo "  Uygulamayı başlat: python src/main.py"
echo "  CLI modu         : python src/main.py --cli"
hr
