"""
Alibaba Paraformer-Large ONNX STT Motoru (100% Çevrimdışı CPU).
Alibaba'nın amiral gemisi Çince konuşma tanıma modeli.
Eşsesli kelimeler, deyimler, xianxia/wuxia terimleri ve hızlı diyaloglarda en yüksek doğruluğu sağlar.
Intel i7-12700H P-Core Affinity ile ~120-130 ms gecikmeyle çalışır (0 MB VRAM tüketir).
"""
import os
import sys
import numpy as np
from typing import Dict, Any, Optional
from groundear.drivers.stt.base_stt import BaseSTT
from groundear.drivers.stt.sensevoice_engine import set_hardware_p_core_affinity
from groundear.utils.audio_normalizer import normalize_audio_peak

try:
    import sherpa_onnx
    HAS_SHERPA = True
except ImportError:
    HAS_SHERPA = False


class ParaformerSTT(BaseSTT):
    """
    100% Yerel Alibaba Paraformer-Large ONNX STT motoru.
    GPU VRAM'ini tamamen çeviri motoruna (NLLB/Qwen) bırakarak
    yalnızca CPU üzerinde çalışır ve SenseVoice'a kıyasla anime repliklerinde
    ve deyimlerde çok daha üstün anlama başarısı gösterir.
    """

    def __init__(self, language: str = "zh", config: Dict[str, Any] = None):
        super().__init__(language, config)

        if self.config.get("system", {}).get("use_p_cores_only", True):
            set_hardware_p_core_affinity()

        self.threads = 4
        user_threads = self.config.get("system", {}).get("cpu_threads", "auto")
        if user_threads != "auto":
            try:
                self.threads = int(user_threads)
            except Exception:
                pass

        # Repo kök dizini ve alternatif model yolları
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
        possible_model_paths = [
            os.path.join(repo_root, "models", "stt", "paraformer", "model.int8.onnx"),
            os.path.join(repo_root, "models", "stt", "paraformer", "model.onnx"),
            os.path.join(repo_root, "models", "paraformer", "model.int8.onnx"),
            os.path.join(repo_root, "models", "paraformer", "model.onnx"),
        ]
        possible_token_paths = [
            os.path.join(repo_root, "models", "stt", "paraformer", "tokens.txt"),
            os.path.join(repo_root, "models", "paraformer", "tokens.txt"),
        ]
        model_path = next((p for p in possible_model_paths if os.path.exists(p)), possible_model_paths[0])
        tokens_path = next((p for p in possible_token_paths if os.path.exists(p)), possible_token_paths[0])

        self.recognizer = None

        from groundear.utils.logger import get_logger
        _log = get_logger()

        if HAS_SHERPA and os.path.exists(model_path) and os.path.exists(tokens_path):
            try:
                self.recognizer = sherpa_onnx.OfflineRecognizer.from_paraformer(
                    paraformer=model_path,
                    tokens=tokens_path,
                    num_threads=self.threads,
                    sample_rate=16000,
                    feature_dim=80,
                    decoding_method="greedy_search",
                    debug=False
                )
                _log.info(f"[STT] Alibaba Paraformer-Large INT8 başarıyla CPU'ya yüklendi (İzlek: {self.threads}, 0 MB VRAM)")
            except Exception as e:
                _log.error(f"[STT Error] Paraformer sherpa-onnx yükleme hatası: {e}")
        else:
            _log.warning(f"[STT Warning] Paraformer model dosyaları eksik: {model_path}")

    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        """16kHz float32 ses dizisini yüksek doğrulukla Çince metne dönüştürür."""
        if len(audio_data) == 0:
            return ""

        duration_sec = len(audio_data) / sample_rate
        if duration_sec < 0.2:
            return ""

        norm_audio = normalize_audio_peak(audio_data)

        if self.recognizer is not None:
            try:
                stream = self.recognizer.create_stream()
                stream.accept_waveform(sample_rate, norm_audio.astype(np.float32))
                self.recognizer.decode_stream(stream)
                text = stream.result.text.strip()
                return text
            except Exception as e:
                print(f"[STT Error] Paraformer çözme hatası: {e}")
                return ""
        return ""

    def unload(self):
        """Paraformer CPU/RAM belleğini serbest bırakır."""
        try:
            if hasattr(self, "recognizer") and self.recognizer is not None:
                del self.recognizer
                self.recognizer = None
            import gc
            gc.collect()
        except Exception as e:
            print(f"[STT Warning] Paraformer unload sırasında hata: {e}")


# Modüler uyumluluk için alias
ParaformerLarge = ParaformerSTT


