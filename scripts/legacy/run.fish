#!/usr/bin/env fish
# ==============================================================================
# Çev2.0 - CachyOS Linux (Fish Shell) Başlatıcı
# ==============================================================================

set -l script_dir (status dirname)
cd $script_dir

# Wayland ve X11 Uyumluluk Bayrakları (KDE Plasma & GNOME için)
set -gx QT_QPA_PLATFORM "wayland;xcb"
set -gx PYTHONIOENCODING "utf-8"

echo "======================================================================"
echo "   Çev2.0 Canlı Altyazı ve Çeviri Motoru (CachyOS Linux - Fish)       "
echo "======================================================================"

# Sanal ortam kontrolü (Fish için .activate.fish)
if test -d .venv
    source .venv/bin/activate.fish
    set PYTHON_CMD python
else if test -d venv
    source venv/bin/activate.fish
    set PYTHON_CMD python
else
    set PYTHON_CMD python3
end

echo "[Bilgi] Kullanılan Python: " ($PYTHON_CMD --version)

# Parametre kontrolü
if test "$argv[1]" = "--diag" -o "$argv[1]" = "-d" -o "$argv[1]" = "diag"
    echo "[Bilgi] Teşhis ve Donanım Testi (Diagnostics) çalıştırılıyor..."
    $PYTHON_CMD diagnostics.py
else if test "$argv[1]" = "--test" -o "$argv[1]" = "-t"
    echo "[Bilgi] Test Videosu Boru Hattı Doğrulaması çalıştırılıyor..."
    $PYTHON_CMD test_video_pipeline.py
else
    echo "[Bilgi] Uygulama Başlatılıyor..."
    $PYTHON_CMD main.py $argv
end
