#!/usr/bin/env bash
# ==============================================================================
# Çev2.0 - Linux (CachyOS / Arch / Ubuntu) Tek Tıkla Kurulum Betiği
# ==============================================================================

set -e
cd "$(dirname "$0")"

echo "======================================================================"
echo "   Çev2.0 Linux Kurulum ve Ortam Hazırlayıcı                          "
echo "======================================================================"

# 1. Python3 ve venv kontrolü
if ! command -v python3 &> /dev/null; then
    echo "[HATA] python3 bulunamadı. Lütfen Python 3.10+ kurun."
    exit 1
fi

# 2. Sanal Ortam (.venv) Oluşturma
if [ ! -d ".venv" ]; then
    echo "\n[1/3] Python sanal ortamı (.venv) oluşturuluyor..."
    python3 -m venv .venv
else
    echo "\n[1/3] Mevcut sanal ortam (.venv) bulundu."
fi

source .venv/bin/activate

# 3. Bağımlılıkları Yükleme
echo "\n[2/3] Gerekli Python kütüphaneleri kuruluyor (pip install)..."
pip install --upgrade pip
pip install -r requirements.txt

# 4. Çalıştırma izinleri
chmod +x run.sh || true
chmod +x setup.sh || true

# 5. Donanım ve Sistem Teşhisi
echo "\n[3/3] Kurulum doğrulama ve donanım teşhis testi başlatılıyor..."
python diagnostics.py

echo "\n======================================================================"
echo "   KURULUM TAMAMLANDI!                                                "
echo "   Uygulamayı başlatmak için: ./run.sh                                "
echo "   Teşhis testini çalıştırmak için: ./run.sh --diag                   "
echo "======================================================================"
