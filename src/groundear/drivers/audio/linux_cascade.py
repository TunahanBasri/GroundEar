"""
GroundEar :: src/drivers/audio/linux_cascade.py
Linux Ses Yakalama — Sistem Çıkış Sesi (Loopback / Monitor) Yakalayıcı
PipeWire Native Monitor → PulseAudio Monitor (@DEFAULT_SINK@.monitor) → SoundDevice Monitor

CachyOS / Arch / Ubuntu için tam uyumlu:
Masaüstü, Firefox veya video oynatıcı seslerini anında yakalar.
"""

from __future__ import annotations

import logging
import subprocess
import threading
import shutil
import numpy as np
from typing import Callable, Optional

from groundear.core.interfaces import BaseAudioDriver

logger = logging.getLogger("groundear.audio.linux")


class LinuxAudioCascade(BaseAudioDriver):
    """
    Linux sistem sesi (Loopback / Monitor) yakalayıcı.
    Mikrofonu DEĞİL, hoparlörden/kulaklıktan çıkan sistem sesini dinler.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        device_name: Optional[str] = None,
        audio_callback: Optional[Callable] = None,
        target_rate: Optional[int] = None,
        chunk_ms: int = 100,
    ) -> None:
        self._target_rate = target_rate or sample_rate
        self.channels = channels
        self.device_name = device_name
        self._callback = audio_callback
        self._chunk_ms = chunk_ms
        self._running = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._current_proc: Optional[subprocess.Popen] = None
        self._backend: Optional[str] = None

    @property
    def sample_rate(self) -> int:
        return self._target_rate

    @property
    def is_running(self) -> bool:
        return self._running.is_set()

    def set_device(self, device_name: Optional[str]) -> None:
        self.device_name = device_name

    def _emit(self, raw_bytes: bytes) -> None:
        if not self._callback or not raw_bytes:
            return
        try:
            # Ham float32 baytları numpy dizisine dönüştür
            audio_np = np.frombuffer(raw_bytes, dtype=np.float32)
            if len(audio_np) > 0:
                self._callback(audio_np)
        except Exception:
            try:
                self._callback(raw_bytes)
            except Exception as e:
                logger.error(f"[Linux Audio] Callback hatası: {e}")

    def _capture_via_parec(self) -> bool:
        """
        PulseAudio / PipeWire üzerinden '@DEFAULT_SINK@.monitor' sesini doğrudan çeker.
        Linux'ta sistem sesini yakalamanın en kararlı ve standart yoludur.
        """
        if not shutil.which("parec"):
            return False

        cmd = [
            "parec",
            "--format=float32le",
            f"--rate={self._target_rate}",
            "--channels=1",
            "-d", "@DEFAULT_SINK@.monitor"
        ]

        logger.info("PipeWire/PulseAudio Loopback başlatılıyor (parec @DEFAULT_SINK@.monitor)...")
        print("[Audio] PipeWire Sistem Sesi Yakalama Aktif (Monitor Loopback)!")
        chunk_bytes = int(self._target_rate * (self._chunk_ms / 1000.0) * 4)  # float32 = 4 byte

        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self._current_proc = proc
            while self._running.is_set():
                raw = proc.stdout.read(chunk_bytes)
                if not raw:
                    break
                self._emit(raw)
            try:
                proc.terminate()
            except Exception:
                pass
            return True
        except Exception as e:
            logger.warning("parec hatası: %s", e)
            return False

    def _capture_via_pw_record(self) -> bool:
        """PipeWire yerel 'pw-record' ile çıkış sesini dinler."""
        if not shutil.which("pw-record"):
            return False

        cmd = [
            "pw-record",
            "--format=f32",
            f"--rate={self._target_rate}",
            "--channels=1",
            "--target=@DEFAULT_AUDIO_SINK@",
            "-"
        ]

        logger.info("PipeWire pw-record ile çıkış sesi dinleniyor...")
        chunk_bytes = int(self._target_rate * (self._chunk_ms / 1000.0) * 4)

        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self._current_proc = proc
            while self._running.is_set():
                raw = proc.stdout.read(chunk_bytes)
                if not raw:
                    break
                self._emit(raw)
            try:
                proc.terminate()
            except Exception:
                pass
            return True
        except Exception as e:
            logger.warning("pw-record hatası: %s", e)
            return False

    def _capture_via_sounddevice(self) -> bool:
        """
        sounddevice ile sistem monitor aygıtını bulup dinler.
        """
        try:
            import sounddevice as sd

            devices = sd.query_devices()
            monitor_idx = None

            # Adında 'monitor' veya 'Loopback' geçen girdi aygıtını ara
            for idx, dev in enumerate(devices):
                if dev.get("max_input_channels", 0) > 0:
                    name = dev.get("name", "").lower()
                    if "monitor" in name or "loopback" in name:
                        monitor_idx = idx
                        logger.info("Monitor ses aygıtı bulundu: [%d] %s", idx, dev.get("name"))
                        break

            chunk_frames = int(self._target_rate * self._chunk_ms / 1000)

            def _sd_callback(indata: np.ndarray, frames: int, time, status) -> None:
                mono = indata.mean(axis=1) if indata.ndim > 1 else indata[:, 0]
                self._callback(mono.astype(np.float32).tobytes())

            kwargs = {
                "samplerate": self._target_rate,
                "channels": 1,
                "dtype": "float32",
                "blocksize": chunk_frames,
                "callback": _sd_callback,
            }
            if monitor_idx is not None:
                kwargs["device"] = monitor_idx

            logger.info("sounddevice loopback başlatılıyor (device=%s)...", monitor_idx)
            with sd.InputStream(**kwargs):
                while self._running.is_set():
                    sd.sleep(100)
            return True
        except Exception as e:
            logger.warning("sounddevice monitor hatası: %s", e)
            return False

    def _run(self) -> None:
        # 1. Öncelik: parec (@DEFAULT_SINK@.monitor - En güvenilir)
        if self._capture_via_parec():
            return

        # 2. Öncelik: pw-record
        if self._capture_via_pw_record():
            return

        # 3. Öncelik: sounddevice monitor
        if self._capture_via_sounddevice():
            return

        logger.error("Linux üzerinde hiçbir sistem ses yakalama kaynağı açılamadı!")

    def start(self, callback: Optional[Callable] = None) -> None:
        if callback:
            self._callback = callback
        if self._running.is_set():
            return
        self._running.set()
        self._thread = threading.Thread(target=self._run, name="linux-audio-monitor", daemon=True)
        self._thread.start()
        logger.info("Linux sistem ses dinleyicisi başlatıldı.")

    def stop(self) -> None:
        self._running.clear()
        if self._current_proc:
            try:
                self._current_proc.terminate()
            except Exception:
                pass
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
        logger.info("Linux sistem ses dinleyicisi durduruldu.")
