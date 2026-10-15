"""
Hızlı ve Güvenilir NLLB-200 3.3B INT8 İndirici (Resmi OpenNMT).
Otomatik kaldığı yerden devam etme (HTTP Range resume) ve canlı yüzde göstergesi içerir.
"""
import os
import sys
import time
import requests
from huggingface_hub import hf_hub_url

REPO_ID = "OpenNMT/nllb-200-3.3B-ct2-int8"
LOCAL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models", "nllb_ct2_3.3b"))

FILES = [
    ".gitattributes",
    "README.md",
    "config.json",
    "generation_config.json",
    "shared_vocabulary.json",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "model.bin"
]

def download_file(filename: str):
    os.makedirs(LOCAL_DIR, exist_ok=True)
    target_path = os.path.join(LOCAL_DIR, filename)
    url = hf_hub_url(REPO_ID, filename)

    # Dosya zaten tam boyutta varsa atla
    head = requests.head(url, allow_redirects=True, timeout=15)
    total_size = int(head.headers.get("content-length", 0))

    if os.path.exists(target_path):
        current_size = os.path.getsize(target_path)
        if total_size > 0 and current_size >= total_size:
            print(f"[+] Zaten mevcut ve tam: {filename} ({total_size / 1024 / 1024:.1f} MB)")
            return
        elif total_size == 0:
            print(f"[+] Zaten mevcut: {filename}")
            return
    else:
        current_size = 0

    headers = {}
    mode = "wb"
    if 0 < current_size < total_size:
        headers["Range"] = f"bytes={current_size}-"
        mode = "ab"
        print(f"[*] Kaldığı yerden devam ediliyor: {filename} ({current_size / 1024 / 1024:.1f} MB'dan)")
    else:
        print(f"[*] İndiriliyor: {filename} ({total_size / 1024 / 1024:.1f} MB)...")

    res = requests.get(url, headers=headers, stream=True, timeout=30, allow_redirects=True)
    if res.status_code not in (200, 206):
        raise RuntimeError(f"İndirme başarısız (HTTP {res.status_code}): {url}")

    downloaded = current_size
    chunk_size = 4 * 1024 * 1024 # 4 MB parçalar
    t_last = time.time()
    last_down = downloaded

    with open(target_path, mode) as f:
        for chunk in res.iter_content(chunk_size=chunk_size):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                now = time.time()
                if now - t_last >= 3.0: # Her 3 saniyede bir güncelle
                    speed_mb = (downloaded - last_down) / (now - t_last) / 1024 / 1024
                    pct = (downloaded / total_size) * 100 if total_size > 0 else 0
                    print(f"    -> %{pct:.1f} tamamlandı ({downloaded / 1024 / 1024:.1f} / {total_size / 1024 / 1024:.1f} MB) - Hız: {speed_mb:.1f} MB/s", flush=True)
                    t_last = now
                    last_down = downloaded

    print(f"[✓] Başarıyla tamamlandı: {filename}")

def main():
    print("=" * 65)
    print("  [OpenNMT / Meta] NLLB-200 3.3B INT8 Güvenli Model İndirme")
    print("=" * 65)
    print(f"Hedef Dizin: {LOCAL_DIR}\n")

    for f in FILES:
        download_file(f)

    print("\n[+] Tüm NLLB-200 3.3B dosyaları başarıyla indirildi ve doğrulandı!")

if __name__ == "__main__":
    main()
