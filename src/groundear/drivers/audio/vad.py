"""
GroundEar :: Gerçek Zamanlı ve Sıfır-Tahsisli Voice Activity Detector.
Akustik Enerji (RMS / BGM Dayanıklı) ve Silero-VAD v5 ONNX modlarını destekler.
Anime, Donghua ve filmlerdeki yüksek arka plan müziklerinde (BGM) kilitlenmeyi önler.
"""
import os
import threading
import numpy as np
from typing import Optional
from groundear.drivers.audio.ring_buffer import AudioRingBuffer


VAD_PROFILES = {
    "gaming": {
        "silence_threshold_sec": 0.40,
        "chunk_duration_sec": 4.0,
        "name": "Hızlı Diyalog / Oyun Modu",
        "description": "400 ms sessizlik toleransı — Hızlı tempolu oyun diyalogları için anlık tepki."
    },
    "fast": {
        "silence_threshold_sec": 0.40,
        "chunk_duration_sec": 4.0,
        "name": "Hızlı Diyalog / Oyun Modu",
        "description": "400 ms sessizlik toleransı — Hızlı tempolu oyun diyalogları için anlık tepki."
    },
    "music_anime": {
        "silence_threshold_sec": 0.75,
        "chunk_duration_sec": 4.5,
        "name": "Müzik / Anime / Şarkı Modu",
        "description": "750 ms sessizlik toleransı — Müzikli sahneler, anime ve şarkılarda nefes payı korumalı."
    },
    "anime": {
        "silence_threshold_sec": 0.75,
        "chunk_duration_sec": 4.5,
        "name": "Müzik / Anime / Şarkı Modu",
        "description": "750 ms sessizlik toleransı — Müzikli sahneler, anime ve şarkılarda nefes payı korumalı."
    }
}


class VoiceActivityDetector:
    """
    Gerçek zamanlı VAD (Akustik Enerji & Silero-VAD).
    Anime/film arka plan müziklerinde (BGM) kilitlenmeyi önlemek için
    'energy' (Akustik Enerji) modu varsayılan ve en dayanıklı moddur.
    'gaming' (400ms) ve 'music_anime' (750ms) profillerini destekler.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        mode: str = "energy",
        threshold: float = 0.005,
        chunk_duration_sec: float = 4.8,
        silence_threshold_sec: float = 0.50,
        profile: Optional[str] = None,
        model_path: Optional[str] = None
    ):
        self.sample_rate = sample_rate
        self.mode = mode.lower() if mode else "energy"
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

        # Konuşma biriktirme tamponu (En az 10 saniye tavan + preroll kapasiteli, donma önleyici)
        self._speech_buffer_capacity = max(int(sample_rate * 10.0), self.max_chunk_samples) + self.preroll_samples
        self._speech_buffer = np.zeros(self._speech_buffer_capacity, dtype=np.float32)
        self._speech_len = 0

        self._silent_samples_count = 0
        self._is_speaking = False

        # Silero-VAD değişkenleri
        self._vad_model = None
        self._vad_iter = None
        self._vad_stream_buf = np.zeros(8192, dtype=np.float32)
        self._vad_buf_len = 0

        # Enerji modu eşiği (RMS) ve uyarlamalı gürültü tabanı (Adaptive Noise Floor)
        self.energy_threshold = self.threshold if self.threshold < 0.1 else 0.005
        self._bg_noise_rms = self.energy_threshold

        if self.mode in ("silero", "hybrid"):
            try:
                from silero_vad import load_silero_vad, VADIterator
                self._vad_model = load_silero_vad(onnx=True)
                silero_thresh = 0.35 if self.threshold < 0.1 else self.threshold
                self._vad_iter = VADIterator(
                    self._vad_model,
                    threshold=silero_thresh,
                    sampling_rate=self.sample_rate,
                    min_silence_duration_ms=int(silence_threshold_sec * 1000),
                    speech_pad_ms=100
                )
                print(f"[VAD] Silero-VAD v5 Modu Aktif (Eşik: {silero_thresh}, Sessizlik: {silence_threshold_sec}s, Tavan: {chunk_duration_sec}s)")
            except Exception as e:
                print(f"[VAD Warning] Silero-VAD başlatılamadı, Akustik Enerji Moduna geçiliyor: {e}")
                self.mode = "energy"

        if self.mode == "energy":
            print(f"[VAD] Akustik Enerji (RMS) Modu Aktif (Eşik: {self.energy_threshold}, Sessizlik: {silence_threshold_sec}s, Tavan: {chunk_duration_sec}s)")

    def process_chunk(self, audio_chunk: np.ndarray) -> Optional[np.ndarray]:
        """
        Gelen 16kHz float32 ses parçasını sıfır Python nesnesi tahsisiyle işler.
        Bozuk veri, NaN, Inf, çok kanallı veya sıfır boyutlu girdilere karşı tamamen korumalıdır.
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
            start_speech = False
            end_speech = False

            # Enerji / RMS hesaplama (Uyarlamalı gürültü tabanı ile)
            try:
                rms = float(np.sqrt(np.mean(np.square(audio_chunk)))) if n > 0 else 0.0
                if not np.isfinite(rms):
                    rms = 0.0
            except Exception:
                rms = 0.0

            if not self._is_speaking and not start_speech:
                # Sessizlikte arka plan gürültü tabanını yavaşça takip et (EMA, tavan 0.025 ile sınırlandırılmış)
                self._bg_noise_rms = min(0.96 * self._bg_noise_rms + 0.04 * rms, 0.025)

            dynamic_thresh = max(self.energy_threshold, self._bg_noise_rms * 2.2)
            is_loud = rms > dynamic_thresh

            if self.mode == "energy" or self._vad_iter is None:
                if is_loud:
                    self._silent_samples_count = 0
                    if not self._is_speaking:
                        start_speech = True
                else:
                    if self._is_speaking:
                        self._silent_samples_count += n
                        if self._silent_samples_count >= self.silence_threshold_samples:
                            end_speech = True
            else:
                # Silero VAD Akışı
                rem_len = self._vad_buf_len
                total_len = rem_len + n
                if total_len > len(self._vad_stream_buf):
                    new_buf = np.zeros(max(total_len * 2, 8192), dtype=np.float32)
                    if rem_len > 0:
                        new_buf[:rem_len] = self._vad_stream_buf[:rem_len]
                    self._vad_stream_buf = new_buf

                self._vad_stream_buf[rem_len:total_len] = audio_chunk

                idx = 0
                while idx + 512 <= total_len:
                    sub = self._vad_stream_buf[idx : idx + 512]
                    idx += 512
                    ev = self._vad_iter(sub)
                    if ev is not None:
                        if "start" in ev:
                            start_speech = True
                        if "end" in ev:
                            end_speech = True

                remaining = total_len - idx
                if remaining > 0 and idx > 0:
                    self._vad_stream_buf[:remaining] = self._vad_stream_buf[idx:total_len]
                self._vad_buf_len = remaining

                # Güvenlik ağı: Eğer ses bariz şekilde yüksekse ama Silero takıldıysa zorla başlat
                if is_loud and not self._is_speaking and (rms > max(0.018, self._bg_noise_rms * 3.2)):
                    start_speech = True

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

                # Segment bitişi (sessizlik veya tavan süre)
                if end_speech or self._speech_len >= self.max_chunk_samples:
                    if self._speech_len >= int(self.sample_rate * 0.20):  # Minimum 200ms gerçek konuşma
                        segment = self._speech_buffer[:self._speech_len].copy()
                        self._speech_len = 0
                        self._is_speaking = False
                        self._silent_samples_count = 0
                        self._preroll_ring.clear()
                        if self._vad_iter is not None:
                            self._vad_iter.reset_states()
                        return segment
                    else:
                        self._speech_len = 0
                        self._is_speaking = False
                        self._silent_samples_count = 0
                        if self._vad_iter is not None:
                            self._vad_iter.reset_states()
            else:
                self._preroll_ring.write(audio_chunk)

            return None

    def reset(self):
        """VAD durumunu ve tamponlarını temizler."""
        with self._lock:
            self._speech_len = 0
            self._is_speaking = False
            self._silent_samples_count = 0
            self._vad_buf_len = 0
            self._preroll_ring.clear()
            if self._vad_iter is not None:
                self._vad_iter.reset_states()

    def set_profile(self, profile_name: str):
        """
        VAD profilini çalışma anında dinamik olarak günceller.
        'gaming' (400 ms) veya 'music_anime' (750 ms) modları arasında geçiş sağlar.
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
                if self._vad_iter is not None:
                    self._vad_iter.min_silence_duration_ms = int(self.silence_threshold_sec * 1000)
                print(f"[VAD] Dinamik Profil Değiştirildi: {prof['name']} (Sessizlik: {self.silence_threshold_sec}s, Tavan: {self.chunk_duration_sec}s)")

