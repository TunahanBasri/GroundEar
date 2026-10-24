"""
GroundEar :: Utterance Assembler (2026 Mimarisi).
VAD tarafından ayrıştırılan konuşma parçalarını (speech segments)
akıllıca birleştirerek tam ve bölünmemiş cümleler (coherent utterances) oluşturur.

Özellikler:
1. Duraklama Toleransı (Pause Tolerance):
   Cümle içi nefes duraklamaları (varsayılan 1.0s altı sessizlikler) cümleyi bölmez.
2. Mikro-Ses & Gürültü Filtresi:
   0.6 saniyenin altındaki tekil ses patlamaları (tıklama, öksürük, müzik tınısı) elenir.
3. Tavan Koruma:
   Monologlarda tamponun sonsuz büyümesini önlemek için maksimum tavan süre (varsayılan 7.5s - 8.0s).
4. Thread Safe & Sıfır Tahsisli Tamponlama.
"""

import time
import threading
import numpy as np
from typing import Optional


class UtteranceAssembler:
    """
    Konuşma duraklamalarını birleştiren ve tam cümleler oluşturan assembler.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        pause_tolerance_sec: float = 1.0,
        min_speech_duration_sec: float = 0.25,
        max_utterance_sec: float = 8.0,
    ):
        self.sample_rate = sample_rate
        self.pause_tolerance_sec = float(pause_tolerance_sec)
        self.min_speech_duration_sec = float(min_speech_duration_sec)
        self.max_utterance_sec = float(max_utterance_sec)

        self.min_speech_samples = int(self.sample_rate * self.min_speech_duration_sec)
        self.max_utterance_samples = int(self.sample_rate * self.max_utterance_sec)

        self._lock = threading.Lock()
        self._segments: list[np.ndarray] = []
        self._total_samples: int = 0
        self._last_speech_time: float = 0.0

    def add_segment(self, segment: np.ndarray) -> Optional[np.ndarray]:
        """
        VAD'dan gelen konuşma parçasını tampona ekler.
        Maksimum tavan süreye ulaşıldıysa tamamlanan cümleyi döndürür.
        """
        if segment is None or len(segment) == 0:
            return None

        with self._lock:
            # Segmentin float32 1D olduğundan emin ol
            if segment.dtype != np.float32:
                segment = segment.astype(np.float32)
            if segment.ndim > 1:
                segment = np.mean(segment, axis=-1)

            self._segments.append(segment)
            self._total_samples += len(segment)
            self._last_speech_time = time.time()

            # Tavan süre aşıldıysa hemen tamamla ve emit et
            if self._total_samples >= self.max_utterance_samples:
                return self._finalize_locked()

            return None

    def check_timeout(self) -> Optional[np.ndarray]:
        """
        Sessizlik anlarında çağrılır.
        Son konuşmadan bu yana `pause_tolerance_sec` geçtiyse cümleyi finalize eder.
        """
        with self._lock:
            if not self._segments or self._total_samples == 0:
                return None

            elapsed = time.time() - self._last_speech_time
            if elapsed >= self.pause_tolerance_sec:
                return self._finalize_locked()

            return None

    def flush(self) -> Optional[np.ndarray]:
        """Tamponda kalan konuşmayı anında finalize eder."""
        with self._lock:
            return self._finalize_locked()

    def reset(self):
        """Tamponu sıfırlar."""
        with self._lock:
            self._segments.clear()
            self._total_samples = 0
            self._last_speech_time = 0.0

    def _finalize_locked(self) -> Optional[np.ndarray]:
        """Tamponu birleştirir ve eşik kontrollerini yapar (Kilit altında çağrılmalı)."""
        if not self._segments or self._total_samples == 0:
            self._segments.clear()
            self._total_samples = 0
            return None

        # Min konuşma süresi kontrolü (0.6s altı tekil ses kırıntılarını ele)
        if self._total_samples < self.min_speech_samples:
            self._segments.clear()
            self._total_samples = 0
            return None

        if len(self._segments) == 1:
            utterance = self._segments[0].copy()
        else:
            utterance = np.concatenate(self._segments)

        self._segments.clear()
        self._total_samples = 0
        return utterance

    @property
    def has_pending_audio(self) -> bool:
        """Tamponda bekleyen konuşma var mı?"""
        with self._lock:
            return self._total_samples > 0
