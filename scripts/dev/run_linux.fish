#!/usr/bin/env fish
# =====================================================================
# GroundEar :: CachyOS Fish Shell Canlı Altyazı Başlatıcı (Dev Modu)
# =====================================================================

set SCRIPT_DIR (status dirname)
set PROJECT_ROOT (builtin realpath "$SCRIPT_DIR/../..")
cd $PROJECT_ROOT

echo "======================================================================"
echo "   GroundEar - CachyOS (Fish Shell) Canli Altyazi Hatti"
echo "   STT: Alibaba SenseVoice-Small ONNX (CPU, 0 MB VRAM)"
echo "   MT : Cift Motor (NLLB 1.3B Hizli | MADLAD 3B Edebi)"
echo "======================================================================"

# 1. Sanal Ortam (.venv) Kontrolü
if not test -d ".venv"
    echo "[*] Sanal ortam (.venv) oluşturuluyor..."
    python3 -m venv .venv
    echo "[*] Gerekli kütüphaneler kuruluyor..."
    .venv/bin/pip install --upgrade pip
    .venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
    .venv/bin/pip install -r requirements_linux.txt
end

set PYTHON_BIN "$PROJECT_ROOT/.venv/bin/python3"
if not test -f "$PYTHON_BIN"
    set PYTHON_BIN (which python3)
end

echo "[*] Python Motoru: $PYTHON_BIN"
set -x PYTHONPATH "$PROJECT_ROOT/src"
set -x PYTHONDONTWRITEBYTECODE 1

# 2. Eski __pycache__ temizliği
find "$PROJECT_ROOT/src" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null; or true
echo "[+] __pycache__ temizlendi."

# 3. Modeller Eksikse Otomatik İndir
if not test -f "models/sensevoice/model.int8.onnx"; or begin not test -f "models/madlad400_3b_ct2/model.bin"; and not test -f "models/nllb_ct2_1.3b/model.bin"; end
    echo "[*] Gerekli modeller kontrol ediliyor ve indiriliyor..."
    eval "$PYTHON_BIN" "$PROJECT_ROOT/scripts/setup_models.py"
end

# 4. PipeWire Kontrolü
if command -v pw-cli >/dev/null 2>&1
    echo "[+] PipeWire ses sunucusu devrede."
end

echo "[*] Canli altyazi hatti baslatiliyor..."
eval "$PYTHON_BIN" "$PROJECT_ROOT/src/main.py" $argv
