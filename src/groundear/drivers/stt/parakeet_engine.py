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

# CUDA DLL yollarını (sherpa_onnx/lib ve nvidia/cudnn/bin) sherpa_onnx import edilmeden ÖNCE sisteme tanıt
try:
    from groundear.utils.cuda_setup import setup_cuda_dlls
    setup_cuda_dlls()
except Exception:
    pass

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
        device: Optional[str] = None,
        **kwargs,
    ) -> None:
        super().__init__(language=language, config=config or {})
        self.recognizer: Optional[sherpa_onnx.OfflineRecognizer] = None
        self._custom_model_dir = Path(model_dir) if model_dir else None
        self.device = (device or self.config.get("stt", {}).get("device", "cpu")).lower()
        
        cfg_threads = self.config.get("system", {}).get("cpu_threads", "auto")
        if threads:
            self.threads = int(threads)
        elif cfg_threads != "auto":
            try:
                self.threads = int(cfg_threads)
            except Exception:
                self.threads = min(6, max(2, (os.cpu_count() or 4) // 2))
        else:
            # P-Core Tavanı: Intel/AMD hibrit mimarilerinde 6'dan fazla izlek
            # yavaş verimlilik (E-Core) çekirdeklerine taşarak senkronizasyon bariyerinde
            # gecikmeye yol açar ve işletim sisteminin ses sürücüsünü (PipeWire / WASAPI) aç bırakır.
            # En ideal aralık 4 - 6 P-Core izleğidir.
            self.threads = min(6, max(2, (os.cpu_count() or 4) // 2))

        self.decoding_method = kwargs.get("decoding_method") or self.config.get("stt", {}).get("decoding_method", "greedy_search")
        self.max_active_paths = int(kwargs.get("max_active_paths") or self.config.get("stt", {}).get("max_active_paths", 4))

        self._init_model()

    def set_beam_search(self, enabled: bool, paths: int = 4) -> None:
        """Çalışma zamanında Greedy Search ile Modified Beam Search arasında geçiş yapar."""
        target_method = "modified_beam_search" if enabled else "greedy_search"
        if self.decoding_method == target_method and self.max_active_paths == paths and self.recognizer is not None:
            return
        logger.info(f"[Parakeet] Arama algoritması güncelleniyor: {target_method} (paths={paths})")
        self.decoding_method = target_method
        self.max_active_paths = paths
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

        # CUDA GPU veya CPU Sağlayıcı Ayarı
        provider = "cpu"
        if "cuda" in self.device or "gpu" in self.device:
            try:
                from groundear.utils.cuda_setup import setup_cuda_dlls
                setup_cuda_dlls()
                provider = "cuda"
            except Exception as ce:
                logger.warning(f"[Parakeet CUDA Warning] CUDA DLL hazırlığı başarısız, CPU'ya dönülüyor: {ce}")
                provider = "cpu"

        try:
            self.recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
                encoder=str(encoder),
                decoder=str(decoder),
                joiner=str(joiner),
                tokens=str(tokens),
                num_threads=self.threads if provider == "cpu" else 1,
                sample_rate=16000,
                feature_dim=80,
                decoding_method=self.decoding_method,
                max_active_paths=self.max_active_paths,
                model_type="nemo_transducer",
                provider=provider,
                debug=False,
            )
            mode_desc = f"{self.decoding_method} (paths={self.max_active_paths})" if self.decoding_method == "modified_beam_search" else "greedy_search"
            if provider == "cuda":
                logger.info(f"[STT] ⚡ NVIDIA Parakeet-TDT 0.6B GPU (CUDA) modunda başlatıldı [{mode_desc}]")
            else:
                logger.info(f"[STT] 👑 NVIDIA Parakeet-TDT 0.6B INT8 başarıyla CPU'ya yüklendi [{mode_desc}] (İzlek: {self.threads}, 0 MB VRAM)")
        except Exception as e:
            if provider == "cuda":
                logger.warning(f"[Parakeet CUDA Error] GPU yüklemesi başarısız ({e}), güvenli CPU moduna geçiliyor...")
                try:
                    self.recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
                        encoder=str(encoder),
                        decoder=str(decoder),
                        joiner=str(joiner),
                        tokens=str(tokens),
                        num_threads=self.threads,
                        sample_rate=16000,
                        feature_dim=80,
                        decoding_method=self.decoding_method,
                        max_active_paths=self.max_active_paths,
                        model_type="nemo_transducer",
                        provider="cpu",
                        debug=False,
                    )
                    logger.info(f"[STT] 👑 NVIDIA Parakeet-TDT 0.6B INT8 yedek CPU modunda yüklendi (0 MB VRAM)")
                except Exception as ex2:
                    logger.error(f"[Parakeet Fallback Error] {ex2}", exc_info=True)
                    self.recognizer = None
            else:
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
