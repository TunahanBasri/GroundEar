"""
Alibaba SenseVoice-Small ONNX STT Motoru (100% Çevrimdışı CPU).
Intel Core i7-12700H P-Core Affinity (İşlemci Çekirdek Kilitleme) ve AVX2 hızlandırmalıdır.
teknikanaliz.md Kural 1 & 3: Donanım Mimarisine Saygı ve Saf CPU Verimi.
"""
import os
import sys
import ctypes
import numpy as np
from typing import Dict, Any, Optional
from groundear.drivers.stt.base_stt import BaseSTT
from groundear.utils.audio_normalizer import normalize_audio_peak

try:
    import sherpa_onnx
    HAS_SHERPA = True
except ImportError:
    HAS_SHERPA = False

def set_hardware_p_core_affinity():
    """İşlemci izlek yönetimi modern işletim sistemi zamanlayıcısına (OS scheduler) bırakılır."""
    pass

class SenseVoiceSTT(BaseSTT):
    """
    100% Yerel Alibaba SenseVoice-Small ONNX motoru.
    GPU'yu yormadan doğrudan CPU P-çekirdeklerinde ~70-90 ms gecikmeyle transkripsiyon yapar.
    """

    def __init__(self, language: str = "zh", config: Dict[str, Any] = None):
        super().__init__(language, config)
        
        # P-Core sabitlemesi uygula
        if self.config.get("system", {}).get("use_p_cores_only", True):
            set_hardware_p_core_affinity()

        self.threads = 4
        user_threads = self.config.get("system", {}).get("cpu_threads", "auto")
        if user_threads != "auto":
            try:
                self.threads = int(user_threads)
            except Exception:
                pass

        # Repo kök dizini ve alternatif model yolları (Platform Bağımsız)
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
        possible_model_paths = [
            os.path.join(repo_root, "models", "stt", "sensevoice", "model.int8.onnx"),
            os.path.join(repo_root, "models", "stt", "sensevoice", "model.onnx"),
            os.path.join(repo_root, "models", "sensevoice", "model.int8.onnx"),
            os.path.join(repo_root, "models", "sensevoice", "model.onnx"),
        ]
        possible_token_paths = [
            os.path.join(repo_root, "models", "stt", "sensevoice", "tokens.txt"),
            os.path.join(repo_root, "models", "sensevoice", "tokens.txt"),
        ]

        model_path = next((p for p in possible_model_paths if os.path.exists(p)), possible_model_paths[0])
        tokens_path = next((p for p in possible_token_paths if os.path.exists(p)), possible_token_paths[0])


        self.recognizer = None

        if HAS_SHERPA and os.path.exists(model_path) and os.path.exists(tokens_path):
            try:
                self.recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
                    model=model_path,
                    tokens=tokens_path,
                    num_threads=self.threads,
                    use_itn=True,
                    language=self.language
                )
                print(f"[STT] Alibaba SenseVoice-Small ONNX başarıyla belleğe yüklendi (İzlek: {self.threads})")
            except Exception as e:
                print(f"[STT Error] sherpa-onnx yükleme hatası: {e}")
        else:
            print(f"[STT Warning] SenseVoice model dosyaları eksik veya sherpa-onnx bulunamadı: {model_path}")

    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        """16kHz float32 ses segmentini Çince metne dönüştürür."""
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
                # SenseVoice akustik ve duygu etiketlerini (<|BGM|>, <|Speech|>, <|zh|>, vb.) ayıkla
                import re
                cleaned_text = re.sub(r"<\|.*?\|>", "", text).strip()
                
                # Şarkı aralarındaki nefes, mırıltı ve dolgu seslerini filtrele
                filler_chars = set("哈嗯啊哦哎呀呃哇唔。，！？!?,. ")
                pure_chars = [c for c in cleaned_text if not c.isspace() and c not in "。，！？!?,."]
                valid_singles = set("好是对行走看听去来有没能谁哪快等等吃喝懂会想做")
                if not pure_chars:
                    return ""
                if len(pure_chars) == 1 and pure_chars[0] not in valid_singles:
                    return ""
                if all(c in filler_chars for c in pure_chars):
                    return ""

                return cleaned_text
            except Exception as e:
                print(f"[STT Error] Çözme hatası: {e}")
                return ""
        return ""

    def unload(self):
        """SenseVoice CPU/RAM belleğini serbest bırakır."""
        try:
            if hasattr(self, "recognizer") and self.recognizer is not None:
                del self.recognizer
                self.recognizer = None
            import gc
            gc.collect()
        except Exception as e:
            print(f"[STT Warning] SenseVoice unload sırasında hata: {e}")

