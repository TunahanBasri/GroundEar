#!/usr/bin/env bash
# =====================================================================
# GroundEar :: Linux / CachyOS Sıfırdan Tek Tık Kurulum Betiği (Geliştirici)
# Motorlar: Alibaba SenseVoice (CPU) + NLLB 1.3B (Hızlı) + Google MADLAD 3B (Edebi)
# =====================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$PROJECT_ROOT"

echo "======================================================================"
echo "   GroundEar - Linux (CachyOS / Arch) Temiz Kurulum Başlatılıyor"
echo "   Donanım: RTX 3050 Ti (4GB VRAM) + Intel i7-12700H"
echo "   Çift Motor: 1. NLLB-200 1.3B (Hızlı) | 2. Google MADLAD-400 3B (Edebi)"
echo "======================================================================"

# 1. Python 3 Kontrolü
if ! command -v python3 &> /dev/null; then
    echo "[HATA] python3 bulunamadı! Lütfen Python 3 kurun: sudo pacman -S python"
    exit 1
fi

PY_VER=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "[+] Tespit edilen Python sürümü: $PY_VER"

# 2. Temiz Sanal Ortam (.venv)
if [ -d ".venv" ]; then
    echo "[!] Mevcut .venv bulundu. Temiz kurulum için yenileniyor..."
    rm -rf .venv
fi

echo "[*] Yeni sanal ortam (.venv) oluşturuluyor..."
python3 -m venv .venv
PYTHON_BIN="$PROJECT_ROOT/.venv/bin/python3"
PIP_BIN="$PROJECT_ROOT/.venv/bin/pip"

echo "[*] pip ve temel araçlar güncelleniyor..."
"$PIP_BIN" install --upgrade pip setuptools wheel

# 3. CPU PyTorch Kurulumu
echo "[*] PyTorch CPU sürümü kuruluyor..."
"$PIP_BIN" install torch --index-url https://download.pytorch.org/whl/cpu

# 4. Gerekli Kütüphaneler
echo "[*] Bağımlılıklar yükleniyor (requirements.txt)..."
if [ -f "requirements_linux.txt" ]; then
    "$PIP_BIN" install -r requirements_linux.txt
elif [ -f "requirements.txt" ]; then
    "$PIP_BIN" install -r requirements.txt
fi

# 5. Model Kurulumu
echo "[*] Modeller yapılandırılıyor..."
if [ -f "$PROJECT_ROOT/scripts/setup_models.py" ]; then
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/setup_models.py"
fi

echo "======================================================================"
echo "   Kurulum başarıyla tamamlandı!"
echo "   Başlatmak için: ./scripts/dev/run_linux.sh"
echo "======================================================================"
