"""
GroundEar :: Gerçek Zamanlı ve Sıfır-Tahsisli Voice Activity Detector.
sherpa-onnx Saf C++ ONNX Silero-VAD v5 (Hafif-C++) ve Akustik Enerji (RMS) modlarını destekler.
Anime, Donghua, Oyun ve filmlerdeki yüksek arka plan müziklerinde (BGM) kilitlenmeyi önler.
"""
import os
import threading
import numpy as np
from pathlib import Path
from typing import Optional
from groundear.drivers.audio.ring_buffer import AudioRingBuffer

try:
    import sherpa_onnx
    HAS_SHERPA_ONNX = True
except ImportError:
    HAS_SHERPA_ONNX = False


VAD_PROFILES = {
    "gaming": {
        "silence_threshold_sec": 0.45,
        "chunk_duration_sec": 5.0,
        "name": "Hızlı Diyalog / Oyun Modu",
        "description": "450 ms sessizlik toleransı — Hızlı tempolu oyun diyalogları için anlık tepki."
    },
    "fast": {
        "silence_threshold_sec": 0.45,
        "chunk_duration_sec": 5.0,
        "name": "Hızlı Diyalog / Oyun Modu",
        "description": "450 ms sessizlik toleransı — Hızlı tempolu oyun diyalogları için anlık tepki."
    },
    "music_anime": {
        "silence_threshold_sec": 0.75,
        "chunk_duration_sec": 8.0,
        "name": "Müzik / Anime / Şarkı Modu",
        "description": "750 ms sessizlik toleransı — Müzikli sahneler, anime ve şarkılarda nefes payı korumalı."
    },
    "anime": {
        "silence_threshold_sec": 0.75,
        "chunk_duration_sec": 8.0,
        "name": "Müzik / Anime / Şarkı Modu",
        "description": "750 ms sessizlik toleransı — Müzikli sahneler, anime ve şarkılarda nefes payı korumalı."
    },
    "standard": {
        "silence_threshold_sec": 0.85,
        "chunk_duration_sec": 8.0,
        "name": "Standart / Dengeli Mod",
        "description": "850 ms sessizlik toleransı — Doğal konuşma ve ders videoları için dengeli bağlam."
    }
}


class VoiceActivityDetector:
    """
    Gerçek zamanlı VAD (sherpa-onnx Silero-VAD v5 ve Akustik Enerji).
    Sıfır PyTorch bağımlılığı ile saf C++ ONNX motorunu çalıştırır.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        mode: str = "silero",
        threshold: float = 0.35,
        chunk_duration_sec: float = 8.0,
        silence_threshold_sec: float = 0.75,
        profile: Optional[str] = None,
        model_path: Optional[str] = None
    ):
        self.sample_rate = sample_rate
        self.mode = mode.lower() if mode else "silero"
        self.threshold = threshold

        if profile and profile.lower() in VAD_PROFILES:
            self.profile = profile.lower()
            prof = VAD_PROFILES[self.profile]
            silence_threshold_sec = prof["silence_threshold_sec"]
            chunk_duration_sec = prof["chunk_duration_sec"]
        else:
            self.profile = profile or "custom"

        self.silence_threshold_sec = silence_threshold_sec
        self.chunk_duration_sec = chunk_duration_sec
        self.max_chunk_samples = int(sample_rate * chunk_duration_sec)
        self.silence_threshold_samples = int(sample_rate * silence_threshold_sec)
        self.preroll_samples = int(sample_rate * 0.30)  # 300 ms geçmiş hafıza

        # Thread senkronizasyon kilidi
        self._lock = threading.Lock()

        # 300 ms Pre-roll Ring Buffer (Sıfır tahsisli)
        self._preroll_ring = AudioRingBuffer(capacity_samples=self.preroll_samples * 2)

        # Konuşma biriktirme tamponu (Akustik Enerji modu için)
        self._speech_buffer_capacity = max(int(sample_rate * 12.0), self.max_chunk_samples) + self.preroll_samples
        self._speech_buffer = np.zeros(self._speech_buffer_capacity, dtype=np.float32)
        self._speech_len = 0

        self._silent_samples_count = 0
        self._is_speaking = False

        # Enerji modu eşiği (RMS) ve uyarlamalı gürültü tabanı (Adaptive Noise Floor)
        self.energy_threshold = self.threshold if self.threshold < 0.1 else 0.005
        self._bg_noise_rms = self.energy_threshold

        # sherpa-onnx VoiceActivityDetector nesnesi
        self._sherpa_vad = None

        if self.mode in ("silero", "hybrid"):
            self._init_sherpa_vad(model_path)

        if self.mode == "energy" or self._sherpa_vad is None:
            self.mode = "energy"
            print(f"[VAD] Akustik Enerji (RMS) Modu Aktif (Eşik: {self.energy_threshold}, Sessizlik: {silence_threshold_sec}s, Tavan: {chunk_duration_sec}s)")

    def _init_sherpa_vad(self, model_path: Optional[str] = None):
        """sherpa-onnx Silero VAD motorunu sıfır PyTorch ile başlatır."""
        if not HAS_SHERPA_ONNX:
            print("[VAD Warning] sherpa-onnx kütüphanesi bulunamadı, Akustik Enerji Moduna geçiliyor.")
            self.mode = "energy"
            return

        try:
            # 1. Model yolunu tespit et (Özel model_path veya proje kökü)
            vad_model_file = model_path
            if not vad_model_file or not os.path.exists(vad_model_file):
                repo_root = Path(__file__).resolve().parents[4]
                cand = repo_root / "models" / "vad" / "silero_vad.onnx"
                if cand.exists():
                    vad_model_file = str(cand)

            if not vad_model_file or not os.path.exists(vad_model_file):
                raise FileNotFoundError(f"Silero VAD ONNX modeli diskte bulunamadı: {vad_model_file}")

            silero_thresh = 0.35 if self.threshold < 0.1 else float(self.threshold)
            silero_cfg = sherpa_onnx.SileroVadModelConfig(
                model=str(vad_model_file),
                threshold=silero_thresh,
                min_silence_duration=float(self.silence_threshold_sec),
                min_speech_duration=0.25,
                max_speech_duration=float(self.chunk_duration_sec),
                window_size=512,
            )
            vad_cfg = sherpa_onnx.VadModelConfig(
                silero_vad=silero_cfg,
                sample_rate=self.sample_rate,
                num_threads=1,
                provider="cpu",
                debug=False,
            )
            self._sherpa_vad = sherpa_onnx.VoiceActivityDetector(vad_cfg, buffer_size_in_seconds=30.0)
            self.mode = "silero"
            print(f"[VAD] sherpa-onnx Silero-VAD v5 Aktif (Saf C++ ONNX, Eşik: {silero_thresh}, Model: {Path(vad_model_file).name}, Sessizlik: {self.silence_threshold_sec}s, Tavan: {self.chunk_duration_sec}s)")
        except Exception as e:
            print(f"[VAD Warning] Silero-VAD başlatılamadı, Akustik Enerji Moduna geçiliyor: {e}")
            self.mode = "energy"
            self._sherpa_vad = None

    def process_chunk(self, audio_chunk: np.ndarray) -> Optional[np.ndarray]:
        """
        Gelen 16kHz float32 ses parçasını işler.
        sherpa-onnx Silero VAD veya yedek Akustik Enerji algoritmasını yürütür.
        """
        if audio_chunk is None:
            return None

        try:
            if not isinstance(audio_chunk, np.ndarray):
                audio_chunk = np.asarray(audio_chunk, dtype=np.float32)
            if audio_chunk.ndim > 1:
                audio_chunk = np.mean(audio_chunk, axis=-1)
            if audio_chunk.dtype != np.float32:
                audio_chunk = audio_chunk.astype(np.float32)
            if not np.all(np.isfinite(audio_chunk)):
                audio_chunk = np.nan_to_num(audio_chunk, nan=0.0, posinf=0.0, neginf=0.0)
        except Exception:
            return None

        n = len(audio_chunk)
        if n == 0:
            return None

        with self._lock:
            # 1. sherpa-onnx Silero-VAD Hattı (Öncelikli)
            if self._sherpa_vad is not None and self.mode in ("silero", "hybrid"):
                try:
                    self._sherpa_vad.accept_waveform(audio_chunk)
                    if not self._sherpa_vad.empty():
                        seg = self._sherpa_vad.front
                        samples = np.array(seg.samples, dtype=np.float32)
                        self._sherpa_vad.pop()
                        if len(samples) >= int(self.sample_rate * 0.20):  # Min 200ms
                            return samples
                    return None
                except Exception as vad_err:
                    print(f"[VAD Exception] sherpa-onnx çıkarım hatası: {vad_err}")
                    return None

            # 2. Akustik Enerji (RMS) Yedek Hattı
            start_speech = False
            end_speech = False

            try:
                rms = float(np.sqrt(np.mean(np.square(audio_chunk)))) if n > 0 else 0.0
                if not np.isfinite(rms):
                    rms = 0.0
            except Exception:
                rms = 0.0

            if not self._is_speaking and not start_speech:
                self._bg_noise_rms = min(0.96 * self._bg_noise_rms + 0.04 * rms, 0.025)

            dynamic_thresh = max(self.energy_threshold, self._bg_noise_rms * 2.2)
            is_loud = rms > dynamic_thresh

            if is_loud:
                self._silent_samples_count = 0
                if not self._is_speaking:
                    start_speech = True
            else:
                if self._is_speaking:
                    self._silent_samples_count += n
                    if self._silent_samples_count >= self.silence_threshold_samples:
                        end_speech = True

            # Konuşma Başlangıcı
            if start_speech and not self._is_speaking:
                preroll_data = self._preroll_ring.get_last(self.preroll_samples)
                p_len = len(preroll_data)
                if p_len > 0:
                    self._speech_buffer[:p_len] = preroll_data
                    self._speech_len = p_len
                else:
                    self._speech_len = 0
                self._is_speaking = True
                self._silent_samples_count = 0

            # Konuşma Sürerken
            if self._is_speaking:
                available = self._speech_buffer_capacity - self._speech_len
                to_copy = min(n, available)
                if to_copy > 0:
                    self._speech_buffer[self._speech_len : self._speech_len + to_copy] = audio_chunk[:to_copy]
                    self._speech_len += to_copy

                if end_speech or self._speech_len >= self.max_chunk_samples:
                    if self._speech_len >= int(self.sample_rate * 0.20):
                        segment = self._speech_buffer[:self._speech_len].copy()
                        self._speech_len = 0
                        self._is_speaking = False
                        self._silent_samples_count = 0
                        self._preroll_ring.clear()
                        return segment
                    else:
                        self._speech_len = 0
                        self._is_speaking = False
                        self._silent_samples_count = 0
            else:
                self._preroll_ring.write(audio_chunk)

            return None

    def flush(self) -> Optional[np.ndarray]:
        """Tamponda kalan son konuşma parçasını temizler ve döndürür."""
        with self._lock:
            if self._sherpa_vad is not None and self.mode in ("silero", "hybrid"):
                try:
                    self._sherpa_vad.flush()
                    if not self._sherpa_vad.empty():
                        seg = self._sherpa_vad.front
                        samples = np.array(seg.samples, dtype=np.float32)
                        self._sherpa_vad.pop()
                        return samples
                except Exception:
                    pass
            elif self._is_speaking and self._speech_len >= int(self.sample_rate * 0.20):
                segment = self._speech_buffer[:self._speech_len].copy()
                self._speech_len = 0
                self._is_speaking = False
                self._silent_samples_count = 0
                self._preroll_ring.clear()
                return segment
        return None

    def reset(self):
        """VAD durumunu ve tamponlarını temizler."""
        with self._lock:
            self._speech_len = 0
            self._is_speaking = False
            self._silent_samples_count = 0
            self._preroll_ring.clear()
            if self._sherpa_vad is not None:
                try:
                    self._sherpa_vad.reset()
                except Exception:
                    pass

    def set_profile(self, profile_name: str):
        """
        VAD profilini çalışma anında dinamik olarak günceller.
        'gaming' (450 ms), 'music_anime' (750 ms) veya 'standard' (850 ms).
        """
        key = profile_name.lower().strip()
        if key in VAD_PROFILES:
            with self._lock:
                self.profile = key
                prof = VAD_PROFILES[key]
                self.silence_threshold_sec = prof["silence_threshold_sec"]
                self.chunk_duration_sec = prof["chunk_duration_sec"]
                self.silence_threshold_samples = int(self.sample_rate * self.silence_threshold_sec)
                self.max_chunk_samples = int(self.sample_rate * self.chunk_duration_sec)

                # sherpa-onnx detector'ı yeni eşiklerle hızlıca yeniden başlat
                if self.mode in ("silero", "hybrid"):
                    self._init_sherpa_vad()

                print(f"[VAD] Dinamik Profil Değiştirildi: {prof['name']} (Sessizlik: {self.silence_threshold_sec}s, Tavan: {self.chunk_duration_sec}s)")
