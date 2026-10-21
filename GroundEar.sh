#!/usr/bin/env bash
# ==============================================================================
# GroundEar :: Linux Başlatıcı ve Otomatik Kurulum Asistanı (Launcher)
# ==============================================================================
set -e

# Proje kök dizinine geç
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "======================================================================"
echo "   GroundEar :: Canlı Altyazı & Oyun Çevirmeni (Linux)"
echo "======================================================================"

# 1. Python kontrolü
PYTHON_CMD=""
if command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
elif command -v python &>/dev/null; then
    PYTHON_CMD="python"
else
    echo "[-] HATA: Sisteminizde Python 3 bulunamadı!"
    echo "    Lütfen Python 3.10 veya daha yeni bir sürüm kurun:"
    echo "      Ubuntu/Debian : sudo apt install python3 python3-venv python3-pip"
    echo "      Arch/CachyOS  : sudo pacman -S python python-pip"
    echo "      Fedora        : sudo dnf install python3 python3-pip"
    exit 1
fi

# 2. Sanal ortam (.venv) kontrolü ve otomatik kurulum
VENV_DIR="$SCRIPT_DIR/.venv"
if [ ! -d "$VENV_DIR" ] || [ ! -f "$VENV_DIR/bin/python" ]; then
    echo "[*] İlk çalıştırma tespit edildi. Sanal ortam (.venv) oluşturuluyor..."
    "$PYTHON_CMD" -m venv "$VENV_DIR" || {
        echo "[-] Sanal ortam oluşturulamadı. 'python3-venv' paketinin kurulu olduğundan emin olun."
        exit 1
    }
    
    echo "[*] pip güncelleniyor..."
    "$VENV_DIR/bin/python" -m pip install --upgrade pip --quiet

    echo "[*] Temel bağımlılıklar kuruluyor (requirements.txt)..."
    "$VENV_DIR/bin/python" -m pip install -r requirements.txt --quiet
    
    echo "[+] Kurulum tamamlandı!"
fi

# 3. Ortam değişkenlerini hazırla
export PYTHONPATH="$SCRIPT_DIR/src:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1

# 4. PipeWire / PulseAudio ses sunucusu bilgilendirmesi
if command -v pw-cli &>/dev/null; then
    echo "[+] Ses Sunucusu: PipeWire aktif."
elif command -v pactl &>/dev/null; then
    echo "[+] Ses Sunucusu: PulseAudio aktif."
fi

# 5. GroundEar uygulamasını başlat
echo "[*] GroundEar başlatılıyor..."
exec "$VENV_DIR/bin/python" "$SCRIPT_DIR/src/main.py" "$@"
