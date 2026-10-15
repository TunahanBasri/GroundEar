#!/usr/bin/env fish
# ==============================================================================
# Çev2.0 - CachyOS Linux (Fish Shell) Tek Tıkla Kurulum Betiği
# ==============================================================================

set -l script_dir (status dirname)
cd $script_dir

echo "======================================================================"
echo "   Çev2.0 Linux CachyOS Kurulum ve Ortam Hazırlayıcı (Fish Shell)    "
echo "======================================================================"

# 1. Python3 Kontrolü
if not command -v python3 >/dev/null 2>&1
    echo "[HATA] python3 bulunamadı! Lütfen Python 3.10+ kurun: sudo pacman -S python"
    exit 1
end

# 2. Sanal Ortam (.venv)
if not test -d .venv
    echo "\n[1/3] Python sanal ortamı (.venv) oluşturuluyor..."
    python3 -m venv .venv
else
    echo "\n[1/3] Mevcut sanal ortam (.venv) bulundu."
end

source .venv/bin/activate.fish

# 3. Bağımlılıkları Kurma
echo "\n[2/3] Gerekli kütüphaneler kuruluyor (pip install)..."
pip install --upgrade pip
pip install -r requirements.txt

# 4. İzinleri Ver
chmod +x run.fish run.sh setup.fish setup.sh 2>/dev/null

# 5. Teşhis Testi
echo "\n[3/3] Kurulum doğrulama ve donanım teşhis testi başlatılıyor..."
python diagnostics.py

echo "\n======================================================================"
echo "   KURULUM TAMAMLANDI!                                                "
echo "   Uygulamayı başlatmak için: ./run.fish                              "
echo "   Teşhis testini çalıştırmak için: ./run.fish --diag                 "
echo "======================================================================"
