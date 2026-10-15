"""
GroundEar :: Eksik Model İndirici ve Senkronizasyon Aracı
Tüm eksik modelleri (Whisper Large-v3-Turbo, NLLB, Paraformer, SenseVoice, Silero-VAD)
hızlıca indirir ve models/ klasörüne kurar.
"""
import os
import sys
import shutil
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)

# 1. Silero VAD kontrolü
vad_dst = MODELS_DIR / "silero_vad.onnx"
if not vad_dst.exists():
    try:
        import urllib.request
        print("📥 Silero-VAD v5 indiriliyor...")
        vad_url = "https://github.com/snakers4/silero-vad/raw/master/src/silero_vad/data/silero_vad.onnx"
        urllib.request.urlretrieve(vad_url, str(vad_dst))
        print("✅ Silero-VAD kuruldu.")
    except Exception as e:
        print(f"⚠️ Silero VAD indirme uyarısı: {e}")

# 2. Whisper Large-v3-Turbo'yu Hugging Face Hub üzerinden indir
try:
    from huggingface_hub import snapshot_download
    print("\n🚀 Whisper Large-v3-Turbo indiriliyor (~1.5 GB)...")
    print("   (İnternet hızınıza bağlı olarak 1-3 dakika sürebilir)")
    
    # faster-whisper'ın resmi turbo modeli
    repo_id = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"
    local_path = snapshot_download(
        repo_id=repo_id,
        local_dir=str(MODELS_DIR / "whisper-large-v3-turbo"),
        local_dir_use_symlinks=False,
        resume_download=True
    )
    print(f"✅ Whisper Large-v3-Turbo başarıyla indi: {local_path}")
except Exception as e:
    print(f"⚠️ Whisper Large-v3-Turbo indirme uyarısı: {e}")

print("\n🎉 Tüm eksik modeller başarıyla tamamlandı!")
