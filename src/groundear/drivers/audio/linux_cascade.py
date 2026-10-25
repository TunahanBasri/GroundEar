"""
GroundEar :: src/drivers/audio/linux_cascade.py
Linux Ses Yakalama — Sistem Çıkış Sesi (Loopback / Monitor) Yakalayıcı
PipeWire Native Monitor → PulseAudio Monitor (@DEFAULT_SINK@.monitor) → SoundDevice Monitor

CachyOS / Arch / Ubuntu için tam uyumlu:
Masaüstü, Firefox veya video oynatıcı seslerini anında yakalar.
"""

from __future__ import annotations

import logging
import time
import subprocess
import threading
import shutil
import numpy as np
from typing import Callable, Optional, List, Dict, Any

from groundear.core.interfaces import BaseAudioDriver
from groundear.drivers.audio.resampler import PolyphaseResampler

logger = logging.getLogger("groundear.audio.linux")


class LinuxAudioCascade(BaseAudioDriver):
    """
    Linux sistem sesi (Loopback / Monitor) yakalayıcı.
    Mikrofonu DEĞİL, hoparlörden/kulaklıktan çıkan sistem sesini dinler.
    Native 48kHz dinleme + PolyphaseResampler ile PipeWire xrun (ses bozulması) engellenir.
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
        self._native_rate = 48000
        self._resampler: Optional[PolyphaseResampler] = None

    @staticmethod
    def get_output_devices() -> List[Dict[str, Any]]:
        """Linux üzerindeki aktif ses çıkış aygıtlarını (PulseAudio / PipeWire sinks) listeler."""
        devices = []
        # 1. pactl ile listele (Arch, CachyOS, Ubuntu, Fedora)
        if shutil.which("pactl"):
            try:
                out = subprocess.check_output(["pactl", "list", "short", "sinks"], text=True, stderr=subprocess.DEVNULL)
                for line in out.strip().splitlines():
                    parts = line.split()
                    if len(parts) >= 2:
                        idx, name = parts[0], parts[1]
                        clean_name = name.replace("alsa_output.", "").replace("bluez_output.", "Bluetooth: ")
                        devices.append({"id": name, "name": clean_name, "index": int(idx) if idx.isdigit() else idx})
                if devices:
                    return devices
            except Exception:
                pass

        # 2. sounddevice ile listele
        try:
            import sounddevice as sd
            for idx, dev in enumerate(sd.query_devices()):
                if dev.get("max_output_channels", 0) > 0:
                    devices.append({"id": dev.get("name", f"Aygıt {idx}"), "name": dev.get("name", f"Aygıt {idx}"), "index": idx})
        except Exception:
            pass

        return devices

    @property
    def sample_rate(self) -> int:
        return self._target_rate

    @property
    def is_running(self) -> bool:
        return self._running.is_set()

    def set_device(self, device_name: Optional[str]) -> None:
        self.device_name = device_name
        # Çalışan süreci sonlandırarak ana döngünün yeni seçilen aygıtla yeniden başlamasını sağla
        if self._current_proc:
            try:
                self._current_proc.terminate()
            except Exception:
                pass

    def _emit(self, raw_bytes: bytes) -> None:
        if not self._callback or not raw_bytes:
            return
        try:
            # Ham float32 baytları numpy dizisine dönüştür
            audio_np = np.frombuffer(raw_bytes, dtype=np.float32)
            if len(audio_np) > 0:
                if not np.isfinite(audio_np).all():
                    audio_np = np.nan_to_num(audio_np, copy=False, nan=0.0, posinf=0.0, neginf=0.0)
                if self._resampler is not None:
                    audio_np = self._resampler.process(audio_np)
                self._callback(audio_np)
        except Exception:
            try:
                self._callback(raw_bytes)
            except Exception as e:
                logger.error(f"[Linux Audio] Callback hatası: {e}")

    def _capture_via_parec(self) -> bool:
        """
        PulseAudio / PipeWire üzerinden '@DEFAULT_SINK@.monitor' sesini 48kHz doğal frekansla çeker.
        PipeWire'ı 16kHz'e zorlamayarak xrun (robotik ses/cızırtı) oluşmasını %100 engeller.
        """
        if not shutil.which("parec"):
            return False

        capture_rate = self._native_rate
        self._resampler = PolyphaseResampler(in_rate=capture_rate, out_rate=self._target_rate)

        sink = "@DEFAULT_SINK@.monitor"
        if self.device_name:
            dev_str = str(self.device_name).strip()
            if dev_str:
                sink = dev_str if dev_str.endswith(".monitor") else f"{dev_str}.monitor"

        cmd = [
            "parec",
            "--format=float32le",
            f"--rate={capture_rate}",
            "--channels=1",
            "-d", sink
        ]

        logger.info(f"PipeWire/PulseAudio Loopback başlatılıyor (parec {sink} @ {capture_rate}Hz -> {self._target_rate}Hz)...")
        print(f"[Audio] PipeWire Sistem Sesi Yakalama Aktif ({sink} @ {capture_rate}Hz)!")
        chunk_bytes = int(capture_rate * (self._chunk_ms / 1000.0) * 4)  # float32 = 4 byte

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
        """PipeWire yerel 'pw-record' ile çıkış sesini 48kHz doğal frekansla dinler."""
        if not shutil.which("pw-record"):
            return False

        capture_rate = self._native_rate
        self._resampler = PolyphaseResampler(in_rate=capture_rate, out_rate=self._target_rate)

        cmd = [
            "pw-record",
            "--format=f32",
            f"--rate={capture_rate}",
            "--channels=1",
            "--target=@DEFAULT_AUDIO_SINK@",
            "-"
        ]

        logger.info(f"PipeWire pw-record ile çıkış sesi dinleniyor (@ {capture_rate}Hz -> {self._target_rate}Hz)...")
        chunk_bytes = int(capture_rate * (self._chunk_ms / 1000.0) * 4)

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
        sounddevice ile sistem monitor aygıtını bulup 48kHz ile dinler.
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

            capture_rate = self._native_rate
            self._resampler = PolyphaseResampler(in_rate=capture_rate, out_rate=self._target_rate)
            chunk_frames = int(capture_rate * self._chunk_ms / 1000)

            def _sd_callback(indata: np.ndarray, frames: int, time, status) -> None:
                mono = indata.mean(axis=1) if indata.ndim > 1 else indata[:, 0]
                if not np.isfinite(mono).all():
                    mono = np.nan_to_num(mono, copy=False, nan=0.0, posinf=0.0, neginf=0.0)
                if self._resampler is not None:
                    mono = self._resampler.process(mono)
                self._callback(mono.astype(np.float32))

            kwargs = {
                "samplerate": capture_rate,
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
        while self._running.is_set():
            # 1. Öncelik: parec (En güvenilir ve PipeWire native monitor)
            if self._capture_via_parec():
                if not self._running.is_set():
                    break
                time.sleep(0.25)
                continue

            # 2. Öncelik: pw-record
            if self._capture_via_pw_record():
                if not self._running.is_set():
                    break
                time.sleep(0.25)
                continue

            # 3. Öncelik: sounddevice monitor
            if self._capture_via_sounddevice():
                if not self._running.is_set():
                    break
                time.sleep(0.25)
                continue

            logger.error("Linux üzerinde hiçbir sistem ses yakalama kaynağı açılamadı! 1s sonra tekrar deneniyor...")
            time.sleep(1.0)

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
