import os
import sys
import time
from pathlib import Path
from huggingface_hub import hf_hub_download

REPO_ID = "santhosh/madlad400-3b-ct2"
TARGET_DIR = Path(__file__).resolve().parent.parent / "models" / "madlad400_3b_ct2"

FILES = [
    "config.json",
    "shared_vocabulary.json",
    "sentencepiece.model",
    "model.bin"
]

def download_madlad():
    print(f"=== [GroundEar] Google MADLAD-400 3B (CTranslate2 INT8) İndiriliyor ===")
    print(f"Kaynak Depo : https://huggingface.co/{REPO_ID}")
    print(f"Hedef Dizin : {TARGET_DIR}")
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    
    t0 = time.time()
    for filename in FILES:
        target_path = TARGET_DIR / filename
        if target_path.exists() and target_path.stat().st_size > 1000:
            print(f"[+] Dosya zaten mevcut: {filename} ({target_path.stat().st_size / (1024*1024):.1f} MB)")
            continue
            
        print(f"[*] İndiriliyor: {filename} ...")
        cached_file = hf_hub_download(
            repo_id=REPO_ID,
            filename=filename,
            local_dir=str(TARGET_DIR),
            local_dir_use_symlinks=False
        )
        print(f"[OK] {filename} tamamlandı.")
        
    print(f"\n[BASARILI] MADLAD-400 3B indirildi! Toplam süre: {time.time()-t0:.1f}s")

if __name__ == "__main__":
    download_madlad()
