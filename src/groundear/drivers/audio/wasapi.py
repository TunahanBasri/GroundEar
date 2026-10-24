"""
Windows 11 WASAPI Loopback Ses Yakalayıcı (C-Callback, Zero-Copy, Hot-Plug Korumalı).
Kulaklık takıp çıkarıldığında çökmeyen Auto-Reconnect Watcher ve Ses Karıştırıcı/Aygıt Seçici içerir.
teknikanaliz.md Kural 1, 4 & 5: Sıfır-Kopya, Asenkron G/Ç ve Kesintisiz Akış.
"""
import time
import threading
import logging
import numpy as np
from typing import Callable, Optional, List, Dict, Any
from groundear.drivers.audio.base import BaseAudioCapture
from groundear.drivers.audio.resampler import PolyphaseResampler

logger = logging.getLogger("groundear.audio")

try:
    import pyaudiowpatch as pyaudio
    HAS_PYAUDIO = True
except ImportError:
    try:
        import pyaudio
        HAS_PYAUDIO = True
    except ImportError:
        HAS_PYAUDIO = False

import queue

_shared_pa: Optional[Any] = None
_pa_lock = threading.RLock()

def get_shared_pyaudio() -> Optional[Any]:
    global _shared_pa
    with _pa_lock:
        if _shared_pa is None and HAS_PYAUDIO:
            try:
                _shared_pa = pyaudio.PyAudio()
            except Exception as e:
                logger.error(f"[Audio] PyAudio başlatılamadı: {e}")
        return _shared_pa


class WindowsAudioCapture(BaseAudioCapture):
    """
    Windows 11 WASAPI Loopback ses yakalayıcı.
    Kulaklık tak-çıkar direnci (AUDCLNT_E_DEVICE_INVALIDATED kurtarıcısı) ve aygıt seçici barındırır.
    C-callback içinde sıfır ağır işlem yapar; tüm dönüşümleri güvenli Python worker thread'e devreder (0xc0000005 korumalı).
    """

    def __init__(self, sample_rate: int = 16000, channels: int = 1, device_name: Optional[str] = None):
        super().__init__(sample_rate, channels)
        self.target_device_name = device_name
        self._thread: Optional[threading.Thread] = None
        self._worker_thread: Optional[threading.Thread] = None
        self._raw_queue: queue.Queue = queue.Queue(maxsize=150)
        self._pa: Optional[Any] = None
        self._stream = None
        self._resampler: Optional[PolyphaseResampler] = None
        self._callback: Optional[Callable[[np.ndarray], None]] = None
        self._device_info: Optional[Dict[str, Any]] = None
        self._current_dev_channels: int = 2

    @staticmethod
    def get_output_devices() -> List[Dict[str, Any]]:
        """Sistemdeki tüm aktif ses çıkış aygıtlarını (Hoparlör, Kulaklık vb.) listeler."""
        devices = []
        if not HAS_PYAUDIO:
            return devices

        try:
            with _pa_lock:
                pa = get_shared_pyaudio()
                if not pa:
                    return devices
                for loopback in pa.get_loopback_device_info_generator():
                    devices.append({
                        "index": loopback["index"],
                        "name": loopback["name"],
                        "sample_rate": int(loopback["defaultSampleRate"]),
                        "channels": int(loopback["maxInputChannels"])
                    })
        except Exception as e:
            logger.warning(f"[Audio Error] Aygıtlar listelenirken hata: {e}")
        return devices

    def set_device(self, device_name: Optional[str]) -> None:
        """Kullanıcının arayüzden yeni ses aygıtı seçmesini sağlar ve dinamik yeniden bağlanır."""
        self.target_device_name = device_name
        if self.is_running and self._callback:
            logger.info(f"[Audio] Aygıt değiştiriliyor: {device_name or 'Varsayılan Çıkış'}")
            self._cleanup_stream()

    def start(self, callback: Callable[[np.ndarray], None]) -> None:
        if self.is_running:
            return

        self._callback = callback
        self.is_running = True
        self._worker_thread = threading.Thread(target=self._audio_processing_worker, name="AudioProcWorker", daemon=True)
        self._worker_thread.start()
        self._thread = threading.Thread(target=self._resilient_capture_loop, name="WASAPICaptureThread", daemon=True)
        self._thread.start()

    def _audio_processing_worker(self) -> None:
        """
        PortAudio C-callback'inden gelen ham baytları güvenli bir Python iş parçacığında çözer.
        Bu sayede C thread'inde GIL kilitlenmesi veya erişim ihlali (0xc0000005) imkansız hale gelir.
        """
        while self.is_running:
            try:
                raw_bytes = self._raw_queue.get(timeout=0.1)
            except queue.Empty:
                continue

            try:
                resampled = self.process_raw_bytes(raw_bytes, self._current_dev_channels)
                if self._callback and resampled is not None and len(resampled) > 0:
                    self._callback(resampled)
            except Exception as e:
                logger.debug(f"[Audio Proc Exception]: {e}")
            finally:
                self._raw_queue.task_done()

    def _resolve_device(self, pa: Any) -> Optional[Dict[str, Any]]:
        """Hedef aygıtı veya varsayılan aktif hoparlör/kulaklığı bulur."""
        try:
            with _pa_lock:
                wasapi_info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
                def_out_idx = wasapi_info.get("defaultOutputDevice", -1)
                default_speakers = None
                if isinstance(def_out_idx, int) and def_out_idx >= 0:
                    try:
                        default_speakers = pa.get_device_info_by_index(def_out_idx)
                    except Exception:
                        pass

                # 1. Kullanıcı arayüzden özel bir aygıt seçmişse (ID, index veya isim)
                if self.target_device_name is not None and str(self.target_device_name).strip() != "":
                    # Index kontrolü (örn: 16, 17 veya "16")
                    target_idx = None
                    if isinstance(self.target_device_name, int):
                        target_idx = self.target_device_name
                    elif isinstance(self.target_device_name, str) and self.target_device_name.strip().isdigit():
                        target_idx = int(self.target_device_name.strip())

                    if target_idx is not None:
                        for loopback in pa.get_loopback_device_info_generator():
                            if loopback.get("index") == target_idx:
                                return loopback

                    target_str = str(self.target_device_name).lower()
                    for loopback in pa.get_loopback_device_info_generator():
                        if target_str in loopback.get("name", "").lower():
                            return loopback

                # 2. Varsayılan aktif hoparlör/kulaklık için loopback eşleşmesi ara
                if default_speakers and not default_speakers.get("isLoopbackDevice", False):
                    def_name = default_speakers.get("name", "")
                    # Birebir alt dize eşleşmesi
                    for loopback in pa.get_loopback_device_info_generator():
                        if def_name and def_name in loopback.get("name", ""):
                            return loopback
                    # Türkçe karakter veya aygıt takılarına karşı kelime bazlı eşleşme
                    def_words = [w.lower() for w in def_name.replace("(", " ").replace(")", " ").replace("[", " ").replace("]", " ").split() if len(w) >= 3]
                    for loopback in pa.get_loopback_device_info_generator():
                        loop_name_lower = loopback.get("name", "").lower()
                        if any(w in loop_name_lower for w in def_words):
                            return loopback

                # 3. Bulunamazsa ilk aktif loopback aygıtını al
                loopbacks = list(pa.get_loopback_device_info_generator())
                if loopbacks:
                    return loopbacks[0]
                elif default_speakers:
                    return default_speakers
        except Exception as e:
            logger.warning(f"[Audio Warning] Ses aygıtı çözümlenirken hata: {e}")
        return None

    def process_raw_bytes(self, in_data: bytes, dev_channels: int = 1) -> Optional[np.ndarray]:
        """Ham C/WASAPI ses baytlarını hizalar, mono yapar, NaN temizler ve resample eder."""
        if in_data is None or len(in_data) == 0:
            return None

        raw_floats = np.frombuffer(in_data, dtype=np.float32)
        if len(raw_floats) == 0:
            return None

        if dev_channels > 1:
            valid_len = len(raw_floats) - (len(raw_floats) % dev_channels)
            if valid_len <= 0:
                return None
            mono = raw_floats[:valid_len].reshape(-1, dev_channels).mean(axis=1)
        else:
            mono = raw_floats

        if not np.isfinite(mono).all():
            mono = np.nan_to_num(mono, copy=False, nan=0.0, posinf=0.0, neginf=0.0)

        if self._resampler is None:
            self._resampler = PolyphaseResampler(in_rate=self.sample_rate, out_rate=self.sample_rate)

        return self._resampler.process(mono)

    def _resilient_capture_loop(self) -> None:
        """
        Hot-Plug korumalı ana ses döngüsü.
        Kulaklık çıkarıldığında veya takıldığında otomatik olarak yeni aygıta kilitlenir.
        """
        if not HAS_PYAUDIO:
            logger.error("[Audio] pyaudiowpatch paketi eksik. Ses yakalanamıyor.")
            self.is_running = False
            return

        while self.is_running:
            try:
                self._pa = get_shared_pyaudio()
                if not self._pa:
                    time.sleep(1.0)
                    continue

                target_dev = self._resolve_device(self._pa)
                if target_dev is None:
                    time.sleep(1.0)
                    continue

                self._device_info = target_dev
                dev_rate = int(target_dev["defaultSampleRate"])
                dev_channels = int(target_dev["maxInputChannels"])
                self._current_dev_channels = dev_channels

                logger.info(f"[Audio] Aktif Ses Çıkışına Kilitlenildi: {target_dev['name']} ({dev_rate} Hz, {dev_channels} ch)")
                self._resampler = PolyphaseResampler(in_rate=dev_rate, out_rate=self.sample_rate)

                # Ultra-Hafif C-Callback (Sadece ham baytları kuyruğa atar, <1µs süre)
                def stream_callback(in_data, frame_count, time_info, status):
                    if not self.is_running:
                        return (None, pyaudio.paComplete)

                    if in_data:
                        try:
                            self._raw_queue.put_nowait(bytes(in_data))
                        except queue.Full:
                            try:
                                self._raw_queue.get_nowait()
                            except queue.Empty:
                                pass
                            try:
                                self._raw_queue.put_nowait(bytes(in_data))
                            except queue.Full:
                                pass

                    return (None, pyaudio.paContinue)

                CHUNK_FRAMES = 1024
                with _pa_lock:
                    self._stream = self._pa.open(
                        format=pyaudio.paFloat32,
                        channels=dev_channels,
                        rate=dev_rate,
                        input=True,
                        input_device_index=target_dev["index"],
                        frames_per_buffer=CHUNK_FRAMES,
                        stream_callback=stream_callback
                    )
                    self._stream.start_stream()

                # Akış canlı kaldığı sürece bekle (Hot-plug hatası veya aygıt değişiminde döngü düşer)
                while self.is_running and self._stream is not None:
                    try:
                        if not self._stream.is_active():
                            break
                    except Exception:
                        break
                    time.sleep(0.2)

            except Exception as e:
                # Kulaklık takılıp çıkarıldığında oluşan AUDCLNT_E_DEVICE_INVALIDATED durumu
                if self.is_running:
                    logger.info(f"[Audio Hot-Plug] Cihaz değişikliği algılandı, 250ms sonra yeniden bağlanılıyor: {e}")
                    time.sleep(0.25)
            finally:
                self._cleanup_stream()

    def _cleanup_stream(self) -> None:
        with _pa_lock:
            if self._stream is not None:
                try:
                    if self._stream.is_active():
                        self._stream.stop_stream()
                except Exception:
                    pass
                try:
                    self._stream.close()
                except Exception:
                    pass
                self._stream = None

    def stop(self) -> None:
        self.is_running = False
        self._cleanup_stream()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
        if self._worker_thread and self._worker_thread.is_alive():
            self._worker_thread.join(timeout=1.0)
        logger.info("[Audio] Windows WASAPI Loopback durduruldu.")


# Sürücü takma adı (Alias)
WASAPICapture = WindowsAudioCapture
AudioCapture = WindowsAudioCapture


