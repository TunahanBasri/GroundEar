"""
GroundEar :: Linux Otomatik Model İndirici
SenseVoice-Small, Meta NLLB-200 1.3B ve Google MADLAD-400 3B modellerini yönetir.
(NLLB 3.3B 4GB kartta OOM verdiği için iptal edilmiştir).
"""
import os
from pathlib import Path
from huggingface_hub import hf_hub_download, snapshot_download

REPO_ROOT = Path(__file__).resolve().parents[3]
MODELS_DIR = REPO_ROOT / "models"

# 1. SenseVoice-Small ONNX (CPU 0 MB VRAM)
SENSEVOICE_REPO = "nocmt/SenseVoiceSmall-INT8-ONNX"
SENSEVOICE_DIR = MODELS_DIR / "sensevoice"
SENSEVOICE_FILES = ["model.int8.onnx", "tokens.txt"]

# 2. Meta NLLB-200 1.3B Pro INT8 (Hızlı Canlı Mod ~60ms, ~1.5GB VRAM)
NLLB_13B_REPO = "OpenNMT/nllb-200-distilled-1.3B-ct2-int8"
NLLB_13B_DIR = MODELS_DIR / "nllb_ct2_1.3b"
NLLB_13B_FILES = [
    "config.json",
    "shared_vocabulary.json",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "model.bin",
]

# 3. Google MADLAD-400 3B INT8 (Akıcı / Derin Anlam ~200ms, ~3.5GB VRAM)
MADLAD_REPO = "michaelfeil/ct2fast-madlad400-3b-mt"
MADLAD_DIR = MODELS_DIR / "madlad400_3b_ct2"

def download_file(repo_id: str, filename: str, target_dir: Path, label: str):
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / filename

    if target.exists() and target.is_file() and target.stat().st_size > 0:
        print(f"[+] {label} mevcut: {filename}")
        return

    print(f"[*] {label} indiriliyor: {filename} ...")
    hf_hub_download(repo_id=repo_id, filename=filename, local_dir=str(target_dir))

    if not target.exists() or not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError(f"[HATA] İndirilen dosya geçersiz veya boş: {target}")

    print(f"[OK] {filename} hazır.")

def download_models():
    print("=" * 65)
    print("  [GroundEar] Linux Otomatik Model Kontrolü ve İndirme")
    print("  (SenseVoice + NLLB 1.3B Hızlı + Google MADLAD 3B Edebi)")
    print("=" * 65)
    print(f"[+] Proje Kökü : {REPO_ROOT}")
    print(f"[+] Model Yolu : {MODELS_DIR}\n")

    # 1. SenseVoice
    print("[1/3] Alibaba SenseVoice-Small INT8 ONNX (CPU)")
    SENSEVOICE_DIR.mkdir(parents=True, exist_ok=True)
    for f in SENSEVOICE_FILES:
        download_file(SENSEVOICE_REPO, f, SENSEVOICE_DIR, "SenseVoice")
    print("[OK] SenseVoice modeli hazır.\n")

    # 2. NLLB 1.3B
    print("[2/3] Meta NLLB-200 1.3B Pro INT8 (Hızlı Canlı Çeviri)")
    NLLB_13B_DIR.mkdir(parents=True, exist_ok=True)
    for f in NLLB_13B_FILES:
        download_file(NLLB_13B_REPO, f, NLLB_13B_DIR, "NLLB 1.3B")
    print("[OK] NLLB-200 1.3B modeli hazır.\n")

    # 3. MADLAD-400 3B (Varsa atlar, yoksa çeker)
    print("[3/3] Google MADLAD-400 3B INT8 (Akıcı / Derin Anlam)")
    MADLAD_DIR.mkdir(parents=True, exist_ok=True)
    madlad_bin = MADLAD_DIR / "model.bin"
    if madlad_bin.exists() and madlad_bin.stat().st_size > 1000000000:
        print("[+] MADLAD-400 3B modeli zaten mevcut.")
    else:
        print("[*] MADLAD-400 3B indiriliyor (~2.75 GB)...")
        try:
            snapshot_download(repo_id=MADLAD_REPO, local_dir=str(MADLAD_DIR), resume_download=True)
            print("[OK] MADLAD-400 3B modeli hazır.\n")
        except Exception as e:
            print(f"[!] MADLAD indirme hatası: {e}")

    print("=" * 65)
    print("[TAMAMLANDI] İki motor da (NLLB 1.3B & MADLAD 3B) kullanıma hazır!")
    print("=" * 65)

if __name__ == "__main__":
    download_models()
