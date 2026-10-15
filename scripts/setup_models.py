#!/usr/bin/env python3
"""
GroundEar :: scripts/setup_models.py
İlk Kurulum Asistanı — First-Run Model Downloader

Çalışma mantığı:
  1. hardware.py → sistem tespit edilir
  2. Tier'e göre önerilen model boyutları belirlenir
  3. Kullanıcıdan onay alınır
  4. Hugging Face Hub üzerinden modeller models/ dizinine indirilir

Çalıştır: python scripts/setup_models.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Proje src dizinini sys.path'e ekle
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from groundear.core.hardware import HardwareDetector, HardwareTier, print_profile

# ── Model Katalog ─────────────────────────────────────────────────────────────
# Tier → İndirme planı

MODEL_PLANS = {
    HardwareTier.FULL_GPU: {
        "stt": {
            "name": "Whisper-Small (CUDA INT8)",
            "hf_repo": "Systran/faster-whisper-small",
            "size_gb": 0.45,
            "local_dir": "models/whisper-small"
        },
        "mt": {
            "name": "NLLB-200 1.3B (CUDA INT8)",
            "hf_repo": "facebook/nllb-200-1.3B",
            "size_gb": 1.5,
            "local_dir": "models/nllb-1.3b"
        }
    },
    HardwareTier.HYBRID: {
        "stt": {
            "name": "Whisper-Small (CUDA INT8)",
            "hf_repo": "Systran/faster-whisper-small",
            "size_gb": 0.45,
            "local_dir": "models/whisper-small"
        },
        "mt": {
            "name": "NLLB-200 600M (CPU INT8)",
            "hf_repo": "facebook/nllb-200-distilled-600M",
            "size_gb": 0.6,
            "local_dir": "models/nllb-600m"
        }
    },
    HardwareTier.FULL_CPU_V3: {
        "stt": {
            "name": "Whisper-Tiny (CPU AVX-512 INT8)",
            "hf_repo": "Systran/faster-whisper-tiny",
            "size_gb": 0.15,
            "local_dir": "models/whisper-tiny"
        },
        "mt": {
            "name": "NLLB-200 600M (CPU INT8)",
            "hf_repo": "facebook/nllb-200-distilled-600M",
            "size_gb": 0.6,
            "local_dir": "models/nllb-600m"
        }
    },
    HardwareTier.FULL_CPU_V2: {
        "stt": {
            "name": "SenseVoice-Small (CPU ONNX)",
            "hf_repo": "FunAudioLLM/SenseVoiceSmall",
            "size_gb": 0.24,
            "local_dir": "models/sensevoice-small"
        },
        "mt": {
            "name": "NLLB-200 600M (CPU INT8)",
            "hf_repo": "facebook/nllb-200-distilled-600M",
            "size_gb": 0.6,
            "local_dir": "models/nllb-600m"
        }
    },
    HardwareTier.FULL_CPU_V1: {
        "stt": {
            "name": "SenseVoice-Small (CPU ONNX)",
            "hf_repo": "FunAudioLLM/SenseVoiceSmall",
            "size_gb": 0.24,
            "local_dir": "models/sensevoice-small"
        },
        "mt": {
            "name": "NLLB-200 600M (CPU INT8)",
            "hf_repo": "facebook/nllb-200-distilled-600M",
            "size_gb": 0.6,
            "local_dir": "models/nllb-600m"
        }
    },
}
# Apple Silicon için FULL_GPU planı kullan (MPS benzer VRAM mantığı)
MODEL_PLANS[HardwareTier.APPLE_SILICON] = MODEL_PLANS[HardwareTier.HYBRID]


def _hr() -> None:
    print("━" * 50)


def _ask_yes(prompt: str, default: bool = True) -> bool:
    suffix = " [E/h]" if default else " [e/H]"
    while True:
        ans = input(prompt + suffix + ": ").strip().lower()
        if ans in ("e", "evet", "y", "yes", "") and default:
            return True
        if ans in ("e", "evet", "y", "yes"):
            return True
        if ans in ("h", "hayır", "n", "no", "") and not default:
            return False
        if ans in ("h", "hayır", "n", "no"):
            return False


def download_model(hf_repo: str, local_dir: str) -> bool:
    """huggingface_hub ile model indir."""
    try:
        from huggingface_hub import snapshot_download
        target = ROOT / local_dir
        target.mkdir(parents=True, exist_ok=True)
        print(f"  ⬇  İndiriliyor: {hf_repo}")
        snapshot_download(
            repo_id=hf_repo,
            local_dir=str(target),
            ignore_patterns=["*.msgpack", "flax_model*", "tf_model*", "rust_model*"]
        )
        print(f"  ✅ Tamamlandı → {target}")
        return True
    except ImportError:
        print("  ❌ huggingface_hub kurulu değil. Çalıştır: pip install huggingface_hub")
        return False
    except Exception as e:
        print(f"  ❌ İndirme başarısız: {e}")
        return False


def main() -> None:
    _hr()
    print("  GroundEar :: İlk Kurulum Asistanı")
    _hr()

    # Donanım tespit
    profile = HardwareDetector.detect()
    print_profile(profile)

    # Uygun plan
    plan = MODEL_PLANS.get(profile.tier)
    if plan is None:
        print("⚠️  Bu donanım tier'ı için otomatik plan bulunamadı.")
        print("   Modelleri manuel olarak models/ dizinine yerleştirin.")
        return

    stt_plan = plan["stt"]
    mt_plan  = plan["mt"]
    total_gb = stt_plan["size_gb"] + mt_plan["size_gb"]

    print(f"📦 Önerilen Modeller (Toplam: ~{total_gb:.1f} GB):")
    print(f"   STT : {stt_plan['name']}  (~{stt_plan['size_gb']} GB)")
    print(f"   MT  : {mt_plan['name']}   (~{mt_plan['size_gb']} GB)")
    _hr()

    # Daha önce indirilmiş mi kontrol et
    stt_exists = (ROOT / stt_plan["local_dir"]).exists()
    mt_exists  = (ROOT / mt_plan["local_dir"]).exists()

    if stt_exists and mt_exists:
        print("✅ Tüm önerilen modeller zaten mevcut!")
        if not _ask_yes("Yeniden indirmek ister misin?", default=False):
            print("Kurulum atlandı. Uygulamayı başlatabilirsiniz: python src/main.py")
            return

    # İndirme onayı
    if not _ask_yes(f"\nModeller indirilsin mi? (~{total_gb:.1f} GB)", default=True):
        print("İndirme iptal edildi.")
        return

    success = True
    if not stt_exists or True:
        print(f"\n[STT] {stt_plan['name']}")
        if not download_model(stt_plan["hf_repo"], stt_plan["local_dir"]):
            success = False

    if not mt_exists or True:
        print(f"\n[MT] {mt_plan['name']}")
        if not download_model(mt_plan["hf_repo"], mt_plan["local_dir"]):
            success = False

    _hr()
    if success:
        print("🎉 Kurulum tamamlandı!")
        print("   Başlatmak için: python src/main.py")
    else:
        print("⚠️  Bazı modeller indirilemedi. Ağ bağlantısını kontrol edin.")
        print("   Veya huggingface.co'dan manuel olarak models/ dizinine kopyalayın.")


if __name__ == "__main__":
    main()
