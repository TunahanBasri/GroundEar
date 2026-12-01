#!/usr/bin/env bash
# ==============================================================================
# GroundEar :: Linux Launcher & Automated Setup Assistant
# ==============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

IS_TR=false
if [[ "${LANG:-}" == tr* ]] || [[ "${LC_ALL:-}" == tr* ]]; then
    IS_TR=true
fi

echo "======================================================================"
if $IS_TR; then
    echo "   GroundEar :: Canlı Altyazı, Oyun & Toplantı Çevirmeni (Linux)"
else
    echo "   GroundEar :: Live Subtitle, Game & Meeting Translator (Linux)"
fi
echo "======================================================================"

# 1. Python check
PYTHON_CMD=""
if command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
elif command -v python &>/dev/null; then
    PYTHON_CMD="python"
else
    if $IS_TR; then
        echo "[-] HATA: Sisteminizde Python 3 bulunamadı! Lütfen Python 3.10+ kurun:"
    else
        echo "[-] ERROR: Python 3 not found! Please install Python 3.10+:"
    fi
    echo "      Ubuntu/Debian : sudo apt install python3 python3-venv python3-pip libportaudio2 pulseaudio-utils"
    echo "      Arch/CachyOS  : sudo pacman -S python python-pip"
    echo "      Fedora        : sudo dnf install python3 python3-pip portaudio"
    exit 1
fi

# 2. Virtual environment (.venv) check & automatic setup
VENV_DIR="$SCRIPT_DIR/.venv"
if [ ! -d "$VENV_DIR" ] || [ ! -f "$VENV_DIR/bin/python" ]; then
    if $IS_TR; then
        echo "[*] İlk çalıştırma tespit edildi. Sanal ortam (.venv) oluşturuluyor..."
    else
        echo "[*] First launch detected. Creating virtual environment (.venv)..."
    fi
    "$PYTHON_CMD" -m venv "$VENV_DIR" || {
        if $IS_TR; then
            echo "[-] Sanal ortam oluşturulamadı. 'python3-venv' paketinin kurulu olduğundan emin olun."
        else
            echo "[-] Failed to create virtual environment. Ensure 'python3-venv' is installed."
        fi
        exit 1
    }

    if $IS_TR; then
        echo "[*] pip güncelleniyor..."
    else
        echo "[*] Upgrading pip..."
    fi
    "$VENV_DIR/bin/python" -m pip install --upgrade pip --quiet

    if $IS_TR; then
        echo "[*] Bağımlılıklar kuruluyor (requirements.txt)..."
    else
        echo "[*] Installing dependencies (requirements.txt)..."
    fi
    "$VENV_DIR/bin/python" -m pip install -r requirements.txt --quiet

    if $IS_TR; then
        echo "[+] Kurulum tamamlandı!"
    else
        echo "[+] Setup complete!"
    fi
fi

# 3. Environment variables
export PYTHONPATH="$SCRIPT_DIR/src:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1

# 4. Audio server info
if command -v pw-cli &>/dev/null; then
    if $IS_TR; then echo "[+] Ses Sunucusu: PipeWire aktif."; else echo "[+] Audio Server: PipeWire active."; fi
elif command -v pactl &>/dev/null; then
    if $IS_TR; then echo "[+] Ses Sunucusu: PulseAudio aktif."; else echo "[+] Audio Server: PulseAudio active."; fi
fi

# 5. Launch GroundEar
if $IS_TR; then
    echo "[*] GroundEar başlatılıyor..."
else
    echo "[*] Launching GroundEar..."
fi
exec "$VENV_DIR/bin/python" "$SCRIPT_DIR/src/main.py" "$@"
