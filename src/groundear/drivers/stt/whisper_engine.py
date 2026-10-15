"""
OpenAI Whisper-Small STT Motoru (faster-whisper / CTranslate2 INT8).
RTX 3050 Ti Laptop GPU veya Intel P-Core CPU üzerinde çalışabilir.
"""
import os
import sys
import numpy as np
from typing import Dict, Any, Optional
from groundear.drivers.stt.base_stt import BaseSTT

from groundear.utils.cuda_setup import setup_cuda_dlls
from groundear.utils.audio_normalizer import normalize_audio_peak

# Windows üzerinde CUDA DLL yollarını tek merkezden başlat
setup_cuda_dlls()

try:
    from faster_whisper import WhisperModel
    HAS_WHISPER = True
except ImportError:
    HAS_WHISPER = False


class WhisperSTT(BaseSTT):
    """
    OpenAI Whisper faster-whisper motoru (small / large-v3-turbo).
    Gelişmiş eşsesli çözümleme ve küresel anime bağlamı.
    """

    def __init__(self, language: str = "zh", config: Dict[str, Any] = None, model_size: str = "small"):
        super().__init__(language, config)
        self.model_size = model_size
        self.model = None

        if not HAS_WHISPER:
            print("[STT Warning] faster-whisper kütüphanesi kurulu değil!")
            return

        device = self.config.get("system", {}).get("device", "cuda")
        compute_type = "int8_float16" if device == "cuda" else "int8"

        # models/stt veya models/ altında yerel klasör var mı kontrol et
        from pathlib import Path
        repo_root = Path(__file__).resolve().parent.parent.parent.parent
        possible_candidates = [
            repo_root / "models" / "stt" / f"whisper-{self.model_size}",
            repo_root / "models" / f"whisper-{self.model_size}",
            repo_root / "models" / "stt" / "whisper",
            repo_root / "models" / "whisper",
        ]
        local_candidate = next((p for p in possible_candidates if p.exists()), None)
        model_target = str(local_candidate) if local_candidate else self.model_size

        try:
            print(f"[STT] Whisper-{self.model_size} ({device.upper()} {compute_type}) yükleniyor...")
            self.model = WhisperModel(
                model_target,
                device=device,
                compute_type=compute_type,
                cpu_threads=4
            )
            if device == "cuda":
                # CUDA DLL ve çıkarım testi (Warm-up)
                try:
                    dummy_pcm = np.zeros(1600, dtype=np.float32)
                    _ = list(self.model.transcribe(dummy_pcm, language=self.language, beam_size=1)[0])
                except Exception as cuda_infer_err:
                    print(f"[STT Warning] Whisper CUDA çıkarımı başarısız ({cuda_infer_err}), CPU moduna geçiliyor...")
                    self.model = WhisperModel(model_target, device="cpu", compute_type="int8", cpu_threads=4)
                    print(f"[STT] Whisper-{self.model_size} başarıyla CPU moduna geçirildi.")
            print(f"[STT] Whisper-{self.model_size} hazır.")
        except Exception as e:
            print(f"[STT Error] Whisper GPU yükleme başarısız, CPU fallback deneniyor: {e}")
            try:
                self.model = WhisperModel(model_target, device="cpu", compute_type="int8", cpu_threads=4)
                print(f"[STT] Whisper-{self.model_size} CPU modunda yüklendi.")
            except Exception as ex:
                print(f"[STT Error] Whisper başlatılamadı: {ex}")


    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        """16kHz float32 ses dizisini Çince metne dönüştürür."""
        if len(audio_data) == 0 or self.model is None:
            return ""

        duration_sec = len(audio_data) / sample_rate
        if duration_sec < 0.12:  # 120ms (tek heceli nidalara izin ver)
            return ""

        peak = float(np.max(np.abs(audio_data)))
        # Yalnızca tamamen sıfır sinyal durumunda pas geç
        if peak < 0.001:
            return ""

        norm_audio = normalize_audio_peak(audio_data)

        try:
            segments, _ = self.model.transcribe(
                norm_audio.astype(np.float32),
                language=self.language,
                beam_size=1,  # Canlı gerçek zamanlı mod (~85ms, sıfır kuyruk yığılması)
                vad_filter=False,
                condition_on_previous_text=False,
                repetition_penalty=1.15,  # Şarkı sözlerindeki nakaratları kesmez, prens döngüsünü engeller
                no_repeat_ngram_size=4
            )
            
            text = "".join([s.text for s in segments]).strip()

            # Video / Anime sessizlik ve müzik jenerik halüsinasyonlarını ele
            hallucination_phrases = [
                "词曲", "李宗盛", "谢谢收看", "请不吝赐教", "点赞", "关注", "不吝赐教",
                "字幕", "志愿者", "字幕组", "杨茜茜", "校对", "翻译"
            ]
            for h in hallucination_phrases:
                if h in text and len(text) < 20:
                    return ""

            return text
        except Exception as e:
            print(f"[STT Error] Whisper çözme hatası: {e}")
            return ""

    def unload(self):
        """Whisper GPU/CPU ve CTranslate2 VRAM tamponunu tamamen serbest bırakır."""
        try:
            if hasattr(self, "model") and self.model is not None:
                del self.model
                self.model = None
            import gc
            gc.collect()
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass
        except Exception as e:
            print(f"[STT Warning] Whisper unload sırasında hata: {e}")


class WhisperTurboSTT(WhisperSTT):
    """OpenAI Whisper Large-v3-Turbo motoru (~1.6GB VRAM, yüksek doğruluk)."""
    def __init__(self, language: str = "zh", config: Dict[str, Any] = None):
        super().__init__(language=language, config=config, model_size="large-v3-turbo")


