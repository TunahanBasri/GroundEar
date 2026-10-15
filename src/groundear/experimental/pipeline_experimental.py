"""
GroundEar :: Linux Saf Asenkron Canlı Çeviri Hattı.
STT: Alibaba SenseVoice-Small ONNX (CPU 4 Çekirdek, 0 MB VRAM)
MT : Meta NLLB-200 3.3B INT8 (NVIDIA CUDA, ~3.1 GB VRAM)
Ses: PipeWire / PulseAudio Native Loopback
"""

import os
import sys
import time
import queue
import threading
import numpy as np

# Windows / Linux UTF-8 uyumluluğu
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
        sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass

# Proje kaynak dizinini sys.path'e bağla
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from groundear.drivers.audio.vad import VoiceActivityDetector
from groundear.drivers.stt.sensevoice_engine import SenseVoiceSTT
from groundear.drivers.mt.nllb_engine import NLLBTranslator

if sys.platform == "win32":
    from groundear.drivers.audio.wasapi import WASAPICapture as AudioCapture
else:
    from groundear.drivers.audio.linux_cascade import LinuxAudioCascade as AudioCapture


try:
    from PySide6.QtWidgets import QApplication
    from groundear.ui.overlay import SubtitleOverlay, ControlPanel
    HAS_GUI = True
except Exception:
    HAS_GUI = False


class GroundEarPipeline:
    """
    Saf ve Amaca Özel Boru Hattı:
    SenseVoice (CPU) + Meta NLLB-200 (CUDA).
    PySide6 Şeffaf Masaüstü Altyazısı + Canlı Terminal Telemetrisi (Çift Mod).
    """

    def __init__(self, mt_engine: str = "nllb", nllb_size: str = "1.3b", vad_threshold: float = 0.014, use_gui: bool = True):
        self.mt_engine = mt_engine.lower()
        self.nllb_size = nllb_size
        self.vad_thresh = vad_threshold
        self.running = False
        self.stream_active = True
        self.use_gui = use_gui and HAS_GUI
        self.app = None
        self.overlay = None
        self.panel = None

        if self.use_gui:
            try:
                self.app = QApplication.instance() or QApplication(sys.argv)
                self.overlay = SubtitleOverlay()
                self.panel = ControlPanel(self.overlay)
                self.panel.on_toggle_pipeline.connect(self._on_toggle_stream)
                self.overlay.show()
                print("[+] PySide6 Şeffaf Sinematik Altyazı Penceresi ve Kontrol Masası Hazır!")
            except Exception as e:
                print(f"[!] PySide6 Arayüz başlatılamadı ({e}), saf CLI modunda devam ediliyor.")
                self.use_gui = False
                self.overlay = None
                self.panel = None

        engine_title = "GOOGLE MADLAD-400 3B (DERİN ANLAM)" if self.mt_engine == "madlad" else f"META NLLB-200 {self.nllb_size.upper()} (HIZLI)"

        print("\n" + "=" * 68)
        print(f"  [GroundEar] SENSEVOICE-SMALL + {engine_title} ÇEVİRİ HATTI")
        print("=" * 68)
        print("[*] STT Motoru : Alibaba SenseVoice-Small ONNX (CPU, 0 MB VRAM)")
        print(f"[*] MT Motoru  : {engine_title}")
        print("[*] VAD Modu   : Akustik Enerji RMS (Eşik: 0.014, Sessizlik: 0.75s)")
        print(f"[*] Arayüz     : {'PySide6 Şeffaf Overlay + Terminal' if self.use_gui else 'Saf Terminal (CLI)'}")
        print("[*] Mimari     : STT Anında Göster (~115ms) + MT Arka Planda Ekle")
        print("=" * 68 + "\n")

        # 1. VAD (Ses Aktivite Tespiti)
        self.vad = VoiceActivityDetector(
            sample_rate=16000,
            mode="energy",
            threshold=self.vad_thresh,
            chunk_duration_sec=4.5,
            silence_threshold_sec=0.75,
        )

        # 2. STT (Alibaba SenseVoice ONNX - CPU)
        print("[1/2] Alibaba SenseVoice-Small CPU motoru yükleniyor...")
        self.stt = SenseVoiceSTT(language="zh")

        # 3. MT (MADLAD 3B veya NLLB 1.3B)
        if self.mt_engine == "madlad":
            from groundear.drivers.mt.madlad_engine import MADLAD400Translator
            print("[2/2] Google MADLAD-400 3B INT8 motoru GPU'ya yükleniyor (~3.5GB VRAM, Akıcı SOV)...")
            self.mt = MADLAD400Translator(source_lang="zh", target_lang="tr", compute_type="int8")
        else:
            print(f"[2/2] Meta NLLB-200 {self.nllb_size.upper()} INT8 çeviri motoru yükleniyor (~1.5GB VRAM)...")
            self.mt = NLLBTranslator(source_lang="zh", target_lang="tr", model_variant=self.nllb_size)

        # Asenkron Ayrık Kuyruklar
        self.audio_queue = queue.Queue(maxsize=30)
        self.stt_queue = queue.Queue(maxsize=15)
        self.mt_queue = queue.Queue(maxsize=20)
        self.total_processed = 0

    def _on_toggle_stream(self, is_active: bool):
        self.stream_active = is_active
        if is_active:
            print("[+] Canlı çeviri akışı başlatıldı.")
        else:
            print("[*] Canlı çeviri akışı duraklatıldı.")

    def _on_audio_chunk(self, chunk):
        """Ses kartından gelen veriyi kuyruğa ekler (Windows & Linux uyumlu)."""
        if chunk is not None and self.running and self.stream_active:
            if isinstance(chunk, bytes):
                chunk = np.frombuffer(chunk, dtype=np.float32)
            if len(chunk) > 0:
                try:
                    self.audio_queue.put_nowait(chunk)
                except queue.Full:
                    pass

    def start_live(self):
        """Canlı sistem sesini yakalar ve çeviri hattını başlatır."""
        self.running = True

        try:
            if sys.platform == "win32":
                self.audio_capture = AudioCapture(sample_rate=16000)
                self.audio_capture.start(self._on_audio_chunk)
                print("[+] Windows WASAPI Ses Yakalama Devrede!")
            else:
                self.audio_capture = AudioCapture(audio_callback=self._on_audio_chunk, target_rate=16000)
                self.audio_capture.start()
                print("[+] Linux (PipeWire / PulseAudio) Ses Yakalama Devrede!")
        except Exception as e:
            print(f"[!] Ses yakalama başlatılamadı: {e}")
            return

        t_vad = threading.Thread(target=self._vad_worker, daemon=True, name="VAD-Worker")
        t_stt = threading.Thread(target=self._stt_worker, daemon=True, name="STT-Worker")
        t_mt = threading.Thread(target=self._mt_worker, daemon=True, name="MT-Worker")

        t_vad.start()
        t_stt.start()
        t_mt.start()

        print("\n[*] Dinleme devrede! Çince ses oynatın (Çıkmak için CTRL+C)...")
        if self.use_gui and self.app:
            try:
                self.app.exec()
            except KeyboardInterrupt:
                pass
            finally:
                self.stop()
        else:
            try:
                while self.running:
                    time.sleep(0.1)
            except KeyboardInterrupt:
                print("\n[*] Kullanıcı tarafından durduruldu.")
            finally:
                self.stop()

    def _vad_worker(self):
        while self.running:
            try:
                audio_chunk = self.audio_queue.get(timeout=0.1)

                # Canlı Ses Seviyesi İndikatörü (VU Metre)
                if len(audio_chunk) > 0 and self.use_gui:
                    rms = float(np.sqrt(np.mean(audio_chunk**2)))
                    level_pct = int(min(100, (rms / 0.05) * 100))
                    if self.overlay:
                        self.overlay.update_audio_level(level_pct)
                    if self.panel:
                        self.panel.update_audio_level(level_pct)

                speech_segment = self.vad.process_chunk(audio_chunk)
                if speech_segment is not None and len(speech_segment) > 0:
                    self.stt_queue.put(speech_segment)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[VAD Worker Hata]: {e}")

    def _stt_worker(self):
        """Çince metni ~115ms içinde çıkarır ve ANINDA ekrana yazar."""
        while self.running:
            try:
                audio_seg = self.stt_queue.get(timeout=0.1)
                t_start = time.time()

                zh_text = self.stt.transcribe(audio_seg)
                dur_stt = (time.time() - t_start) * 1000

                if not zh_text or not zh_text.strip():
                    continue

                zh_clean = zh_text.strip()
                # Anında terminalde göster
                print(f"\n[ZH] {zh_clean}  (STT: {dur_stt:.1f}ms)")

                # UI Overlay varsa ekranda canlı göster
                if self.overlay is not None:
                    try:
                        self.overlay.update_chinese(zh_clean)
                    except Exception:
                        pass

                # MT worker'a ilet
                try:
                    self.mt_queue.put_nowait((zh_clean, dur_stt))
                except queue.Full:
                    pass

                self.total_processed += 1
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[STT Worker Hata]: {e}")

    def _mt_worker(self):
        """Arka planda Meta NLLB 3.3B ile Türkçe çeviriyi tamamlar ve ekler."""
        while self.running:
            try:
                zh_clean, dur_stt = self.mt_queue.get(timeout=0.1)

                t_mt_start = time.time()
                tr_text = self.mt.translate(zh_clean)
                dur_mt = (time.time() - t_mt_start) * 1000
                total_dur = dur_stt + dur_mt

                if tr_text and tr_text.strip():
                    tr_clean = tr_text.strip()
                    print(f"[TR] -> {tr_clean}")
                    print(f"      [Telemetri: STT {dur_stt:.0f}ms | MT {dur_mt:.0f}ms | Toplam: {total_dur:.0f}ms]")

                    # UI Overlay varsa ekranda iki dilli olarak güncelle
                    if self.overlay is not None:
                        try:
                            self.overlay.update_bilingual(zh_clean, tr_clean)
                        except Exception:
                            pass

            except queue.Empty:
                continue
            except Exception as e:
                print(f"[MT Worker Hata]: {e}")

    def stop(self):
        self.running = False
        if hasattr(self, "audio_capture"):
            try:
                self.audio_capture.stop()
            except Exception:
                pass
        print(f"[+] Sistem kapatıldı. Toplam işlenen segment: {self.total_processed}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="GroundEar Linux Canli Altyazi")
    parser.add_argument("--cli", action="store_true",
                        help="Sadece terminal ciktisi (PySide6 arayuzunu acmaz)")
    parser.add_argument("--mt", choices=["nllb", "madlad"], default="nllb",
                        help="Çeviri motoru (nllb: Hızlı 1.3B, madlad: Akıcı/Derin Anlam 3B)")
    parser.add_argument("--nllb-size", choices=["1.3b", "3.3b"], default="1.3b",
                        help="NLLB model boyutu (varsayilan: 1.3b)")
    parser.add_argument("--vad-threshold", type=float, default=0.014,
                        help="VAD hassasiyet esigi (varsayilan: 0.014)")
    args = parser.parse_args()

    pipeline = GroundEarPipeline(
        mt_engine=args.mt,
        nllb_size=args.nllb_size,
        vad_threshold=args.vad_threshold,
        use_gui=not args.cli
    )
    pipeline.start_live()

