#!/usr/bin/env bash
# ==============================================================================
# Çev2.0 - Linux (CachyOS / Arch / Ubuntu) Başlatıcı
# ==============================================================================

# Betiğin bulunduğu dizine geç
cd "$(dirname "$0")"

# Wayland ve X11 Uyumluluk Bayrakları (KDE Plasma & GNOME için şeffaflık koruması)
export QT_QPA_PLATFORM="wayland;xcb"
export PYTHONIOENCODING="utf-8"

echo "======================================================================"
echo "   Çev2.0 Canlı Altyazı ve Çeviri Motoru (Linux CachyOS)              "
echo "======================================================================"

# Sanal ortam kontrolü
if [ -d ".venv" ]; then
    source .venv/bin/activate
    PYTHON_CMD="python"
elif [ -d "venv" ]; then
    source venv/bin/activate
    PYTHON_CMD="python"
else
    PYTHON_CMD="python3"
fi

echo "[Bilgi] Kullanılan Python: $($PYTHON_CMD --version) ($PYTHON_CMD)"

# Parametre kontrolü: diagnostics veya normal başlatma
if [ "$1" == "--diag" ] || [ "$1" == "-d" ] || [ "$1" == "diag" ]; then
    echo "[Bilgi] Teşhis ve Donanım Testi (Diagnostics) çalıştırılıyor..."
    $PYTHON_CMD diagnostics.py
elif [ "$1" == "--test" ] || [ "$1" == "-t" ]; then
    echo "[Bilgi] Test Videosu Boru Hattı Doğrulaması çalıştırılıyor..."
    $PYTHON_CMD test_video_pipeline.py
else
    echo "[Bilgi] Uygulama Başlatılıyor..."
    $PYTHON_CMD main.py "$@"
fi
