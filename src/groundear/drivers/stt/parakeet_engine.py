"""
GroundEar :: src/groundear/drivers/stt/parakeet_engine.py
NVIDIA NeMo Parakeet-TDT 0.6B v2 (INT8 ONNX) Sürücüsü.

Özellikler:
1. sherpa-onnx OfflineTransducer motoru ile %100 saf C++ ONNX (Sıfır PyTorch).
2. CPU üzerinde 0 MB VRAM tüketimi (~50-90ms çıkarım süresi).
3. İngilizce konuşma tanımada dünya lideri (%5.5 WER).
4. Otomatik büyük harf (truecasing) ve noktalama işaretleri (. , ? !).
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Optional

import numpy as np

from groundear.core.interfaces import BaseSTTEngine
from groundear.drivers.stt.base_stt import BaseSTT
from groundear.utils.audio_normalizer import normalize_audio_peak

logger = logging.getLogger("groundear.stt.parakeet")

try:
    import sherpa_onnx
    HAS_SHERPA_ONNX = True
except ImportError:
    HAS_SHERPA_ONNX = False


class ParakeetTDTSTT(BaseSTT):
    """NVIDIA Parakeet-TDT 0.6B v2 INT8 ONNX Sürücüsü."""

    def __init__(
        self,
        language: str = "en",
        config: Optional[dict] = None,
        model_dir: Optional[str | Path] = None,
        threads: Optional[int] = None,
        **kwargs,
    ) -> None:
        super().__init__(language=language, config=config or {})
        self.recognizer: Optional[sherpa_onnx.OfflineRecognizer] = None
        self._custom_model_dir = Path(model_dir) if model_dir else None
        
        cfg_threads = self.config.get("system", {}).get("cpu_threads", "auto")
        if threads:
            self.threads = int(threads)
        elif cfg_threads != "auto":
            try:
                self.threads = int(cfg_threads)
            except Exception:
                self.threads = max(1, os.cpu_count() // 2 if os.cpu_count() else 4)
        else:
            self.threads = max(1, os.cpu_count() // 2 if os.cpu_count() else 4)

        self._init_model()

    def _init_model(self) -> None:
        if not HAS_SHERPA_ONNX:
            logger.error("[Parakeet Error] sherpa-onnx kütüphanesi eksik.")
            return

        if self._custom_model_dir and self._custom_model_dir.exists():
            model_dir = self._custom_model_dir
        else:
            from groundear.core.model_manager import get_model_path
            model_dir = get_model_path("stt", "parakeet-tdt-0.6b-v2")

        encoder = model_dir / "encoder.int8.onnx"
        decoder = model_dir / "decoder.int8.onnx"
        joiner = model_dir / "joiner.int8.onnx"
        tokens = model_dir / "tokens.txt"

        if not (encoder.exists() and decoder.exists() and joiner.exists() and tokens.exists()):
            logger.warning(f"[Parakeet Warning] Model dosyaları eksik ({model_dir}).")
            return

        try:
            self.recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
                encoder=str(encoder),
                decoder=str(decoder),
                joiner=str(joiner),
                tokens=str(tokens),
                num_threads=self.threads,
                sample_rate=16000,
                feature_dim=80,
                decoding_method="greedy_search",
                model_type="nemo_transducer",
                provider="cpu",
                debug=False,
            )
            logger.info(f"[STT] NVIDIA Parakeet-TDT 0.6B INT8 başarıyla CPU'ya yüklendi (İzlek: {self.threads}, 0 MB VRAM)")
        except Exception as e:
            logger.error(f"[Parakeet Error] Model yüklenirken hata: {e}", exc_info=True)
            self.recognizer = None

    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        """16kHz float32 ses dizisini yüksek doğrulukla İngilizce metne dönüştürür."""
        if self.recognizer is None or audio_data is None or len(audio_data) == 0:
            return ""

        duration_sec = len(audio_data) / sample_rate
        if duration_sec < 0.20:
            return ""

        try:
            if not isinstance(audio_data, np.ndarray):
                audio_data = np.asarray(audio_data, dtype=np.float32)
            if audio_data.ndim > 1:
                audio_data = np.mean(audio_data, axis=-1)
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)

            norm_audio = normalize_audio_peak(audio_data)

            stream = self.recognizer.create_stream()
            stream.accept_waveform(sample_rate, norm_audio)
            self.recognizer.decode_stream(stream)
            text = stream.result.text.strip()
            return text
        except Exception as e:
            logger.error(f"[Parakeet Transcribe Error]: {e}")
            return ""

    def unload(self) -> None:
        """Parakeet model referansını ve CPU belleğini serbest bırakır."""
        try:
            if self.recognizer is not None:
                del self.recognizer
                self.recognizer = None
            import gc
            gc.collect()
            logger.info("[STT] NVIDIA Parakeet-TDT motoru bellekten tahliye edildi.")
        except Exception as e:
            logger.warning(f"[Parakeet Unload Error]: {e}")


# Modüler geriye dönük uyumluluk takma adı
ParakeetSTT = ParakeetTDTSTT
