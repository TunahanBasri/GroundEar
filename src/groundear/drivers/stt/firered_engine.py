"""
Xiaohongshu FireRedASR-AED ONNX STT Motoru (GPU CUDA Hızlandırmalı / CPU Destekli).
AISHELL-1 %0.57 CER ile Çince konuşma tanıma dünya şampiyonu.
"""
import os
import sys
import numpy as np
from typing import Dict, Any, Optional
from groundear.drivers.stt.base_stt import BaseSTT
from groundear.utils.audio_normalizer import normalize_audio_peak
from groundear.utils.cuda_setup import setup_cuda_dlls

try:
    import sherpa_onnx
    HAS_SHERPA = True
except ImportError:
    HAS_SHERPA = False


class FireRedASRSTT(BaseSTT):
    """
    Xiaohongshu FireRedASR-AED (INT8 ONNX) Konuşma Tanıma Motoru.
    Otomatik CUDA GPU hızlandırması ile çalışır.
    """

    def __init__(self, language: str = "zh", config: Dict[str, Any] = None):
        super().__init__(language, config)

        from groundear.utils.logger import get_logger
        self.logger = get_logger()

        setup_cuda_dlls()

        self.threads = 4
        user_threads = self.config.get("system", {}).get("cpu_threads", "auto")
        if user_threads != "auto":
            try:
                self.threads = int(user_threads)
            except Exception:
                pass

        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
        possible_encoder_paths = [
            os.path.join(repo_root, "models", "stt", "firered_asr_large", "encoder.int8.onnx"),
            os.path.join(repo_root, "models", "firered_asr_large", "encoder.int8.onnx"),
            os.path.join(repo_root, "models", "stt", "firered", "encoder.int8.onnx"),
        ]
        possible_decoder_paths = [
            os.path.join(repo_root, "models", "stt", "firered_asr_large", "decoder.int8.onnx"),
            os.path.join(repo_root, "models", "firered_asr_large", "decoder.int8.onnx"),
            os.path.join(repo_root, "models", "stt", "firered", "decoder.int8.onnx"),
        ]
        possible_token_paths = [
            os.path.join(repo_root, "models", "stt", "firered_asr_large", "tokens.txt"),
            os.path.join(repo_root, "models", "firered_asr_large", "tokens.txt"),
            os.path.join(repo_root, "models", "stt", "firered", "tokens.txt"),
        ]

        encoder_path = next((p for p in possible_encoder_paths if os.path.exists(p)), possible_encoder_paths[0])
        decoder_path = next((p for p in possible_decoder_paths if os.path.exists(p)), possible_decoder_paths[0])
        tokens_path = next((p for p in possible_token_paths if os.path.exists(p)), possible_token_paths[0])

        self.recognizer = None
        self.device = "cpu"

        if HAS_SHERPA and os.path.exists(encoder_path) and os.path.exists(decoder_path) and os.path.exists(tokens_path):
            # 1. Öncelik: CUDA GPU Hızlandırması
            try:
                self.recognizer = sherpa_onnx.OfflineRecognizer.from_fire_red_asr(
                    encoder=encoder_path,
                    decoder=decoder_path,
                    tokens=tokens_path,
                    num_threads=self.threads,
                    decoding_method="greedy_search",
                    provider="cuda",
                    debug=False
                )
                self.device = "cuda"
                self.logger.info(f"[STT] Xiaohongshu FireRedASR-AED GPU (CUDA) üzerinde başarıyla yüklendi!")
            except Exception as e_cuda:
                self.logger.warning(f"[STT Warning] FireRedASR CUDA yükleme başarısız ({e_cuda}), CPU moduna geçiliyor...")
                try:
                    self.recognizer = sherpa_onnx.OfflineRecognizer.from_fire_red_asr(
                        encoder=encoder_path,
                        decoder=decoder_path,
                        tokens=tokens_path,
                        num_threads=self.threads,
                        decoding_method="greedy_search",
                        provider="cpu",
                        debug=False
                    )
                    self.device = "cpu"
                    self.logger.info(f"[STT] Xiaohongshu FireRedASR-AED CPU modunda yüklendi (İzlek: {self.threads})")
                except Exception as e_cpu:
                    self.logger.error(f"[STT Error] FireRedASR CPU yükleme hatası: {e_cpu}")
        else:
            self.logger.warning(f"[STT Warning] FireRedASR model dosyaları eksik: {encoder_path}")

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
                self.logger.error(f"[STT Error] FireRedASR çözme hatası: {e}")
                return ""
        return ""

    def unload(self):
        """FireRedASR GPU VRAM ve RAM belleğini serbest bırakır."""
        try:
            if hasattr(self, "recognizer") and self.recognizer is not None:
                del self.recognizer
                self.recognizer = None
            import gc
            gc.collect()
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass
            self.logger.info("[STT] FireRedASR motoru bellekten tahliye edildi.")
        except Exception as e:
            self.logger.warning(f"[STT Warning] FireRedASR unload hatası: {e}")


FireRedASR = FireRedASRSTT
