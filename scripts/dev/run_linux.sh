#!/usr/bin/env bash
# =====================================================================
# GroundEar :: Linux / CachyOS Canlı Çeviri Başlatıcı (Geliştirici Modu)
# =====================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$PROJECT_ROOT"

echo "======================================================================"
echo "   GroundEar - Linux (CachyOS / Arch / Ubuntu) Canli Altyazi Hatti"
echo "   STT: Alibaba SenseVoice-Small ONNX (CPU, 0 MB VRAM)"
echo "   MT : Çift Motor (NLLB-200 1.3B Hızlı | Google MADLAD 3B Edebi)"
echo "======================================================================"

# 1. Sanal Ortam (.venv) Kontrolü
if [ ! -d ".venv" ]; then
    echo "[*] Sanal ortam (.venv) oluşturuluyor..."
    python3 -m venv .venv
    echo "[*] Pip güncelleniyor..."
    .venv/bin/pip install --upgrade pip
    echo "[*] CPU PyTorch kuruluyor (GPU VRAM'i %100 Çeviri Motorlarına kalsın diye)..."
    .venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
    echo "[*] Gerekli kütüphaneler kuruluyor (sherpa-onnx, ctranslate2, PySide6 vb.)..."
    .venv/bin/pip install -r requirements_linux.txt
fi

PYTHON_BIN="$PROJECT_ROOT/.venv/bin/python3"
if [ ! -f "$PYTHON_BIN" ]; then
    PYTHON_BIN="$(which python3)"
fi

echo "[*] Python Motoru: $PYTHON_BIN"
export PYTHONPATH="$PROJECT_ROOT/src"
export PYTHONDONTWRITEBYTECODE=1

# 2. Eski __pycache__ temizliği
find "$PROJECT_ROOT/src" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
echo "[+] __pycache__ temizlendi."

# 3. Model Kontrolü
if [ ! -f "models/sensevoice/model.int8.onnx" ] || { [ ! -f "models/madlad400_3b_ct2/model.bin" ] && [ ! -f "models/nllb_ct2_1.3b/model.bin" ]; }; then
    echo "[*] Gerekli modeller kontrol ediliyor ve indiriliyor..."
    "$PYTHON_BIN" "$PROJECT_ROOT/scripts/setup_models.py"
fi

# 4. PipeWire Kontrolü
if command -v pw-cli >/dev/null 2>&1; then
    echo "[+] PipeWire ses sunucusu devrede."
fi

echo "[*] Canli altyazi hatti baslatiliyor..."
exec "$PYTHON_BIN" "$PROJECT_ROOT/src/main.py" "$@"
