"""
GroundEar :: Qwen3-ASR 0.6B STT Motoru (Resmi qwen_asr kütüphanesi).
Müzik, OST ve vokal ayrıştırma yeteneği yüksek, 0.6B ASR modeli (~1.1GB VRAM).
"""
import sys
from typing import Dict, Any
from unittest.mock import MagicMock
import numpy as np
import torch

# Windows dosya yolundaki Türkçe karakterlerde DyNet C++ çakışmasını önlemek için nagisa mock
sys.modules.setdefault("nagisa", MagicMock())

from groundear.utils.cuda_setup import setup_cuda_dlls
setup_cuda_dlls()

from groundear.drivers.stt.base_stt import BaseSTT
from groundear.utils.audio_normalizer import normalize_audio_peak

try:
    from qwen_asr import Qwen3ASRModel
    HAS_QWEN_ASR = True
except ImportError:
    HAS_QWEN_ASR = False


class Qwen3ASR(BaseSTT):
    """
    Resmi Qwen3-ASR 0.6B konuşma tanıma motoru.
    Şarkı, vokal ve arka plan müziği içeren videolarda yüksek dayanıklılık.
    """

    def __init__(self, language: str = "zh", config: Dict[str, Any] = None):
        super().__init__(language, config)
        self.model = None
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.float16 if torch.cuda.is_available() else torch.float32

        if not HAS_QWEN_ASR:
            print("[Qwen3-ASR Warning] qwen-asr kütüphanesi kurulu değil!")
            return

        try:
            print(f"[STT] Qwen3-ASR 0.6B ({self.device.upper()}) yükleniyor...")
            self.model = Qwen3ASRModel.from_pretrained(
                "Qwen/Qwen3-ASR-0.6B",
                dtype=self.dtype,
                device_map=self.device
            )
            print(f"[STT] Qwen3-ASR 0.6B başarıyla yüklendi ({self.device.upper()}).")
        except Exception as e:
            print(f"[STT Error] Qwen3-ASR yüklenemedi: {e}")

    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        if len(audio_data) == 0 or self.model is None:
            return ""

        duration_sec = len(audio_data) / sample_rate
        if duration_sec < 0.18:
            return ""

        audio_data = normalize_audio_peak(audio_data)
        try:
            lang = "Chinese" if (self.language and "zh" in self.language) else None
            results = self.model.transcribe(
                (audio_data.astype(np.float32), sample_rate),
                language=lang
            )
            if results and len(results) > 0:
                first = results[0]
                text = getattr(first, "text", str(first)).strip()

                # Şarkılardaki tekil mırıldanma/nida seslerini (mmm, oh) ele
                clean_test = text.strip("。，、！？.!? ")
                fillers = {"嗯", "哦", "啊", "呃", "噢", "唔", "嗯嗯", "嗯嗯嗯", "哦哦", "哦哦哦", "啊啊"}
                if clean_test in fillers:
                    return ""

                return text
            return ""
        except Exception as e:
            print(f"[Qwen3-ASR Error]: {e}")
            return ""

    def unload(self) -> None:
        """GPU VRAM tahliye metodu."""
        if self.model is not None:
            del self.model
            self.model = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            print("[STT] Qwen3-ASR VRAM'den tahliye edildi.")
