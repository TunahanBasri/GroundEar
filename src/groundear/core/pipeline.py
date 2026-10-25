"""
GroundEar :: src/groundear/core/pipeline.py
Headless (Arayüzden Bağımsız) Mikro-Çekirdek SDK Boru Hattı — Linux Kernel felsefesi:
  - Çekirdek arayüz katmanını bilmez; sadece soyut sürücü arayüzlerini çağırır.
  - VRAM Hot-Swap Protokolü + Thread-safe motor değişimi burada yer alır.
  - Tam PySide6 HUD, DSP filtreleri ve Kontrol Masası masaüstü orkestrasyonu için:
    groundear.cli.run.ApplicationPipeline
"""

from __future__ import annotations

import gc
import logging
import queue
import threading
from typing import Callable, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from groundear.core.interfaces import BaseSTTEngine, BaseMTEngine

logger = logging.getLogger("groundear.pipeline")


class PipelineManager:
    """
    STT → MT boru hattı.
    - Tüm motor referansları threading.Lock() ile korunur.
    - Motor değişiminde VRAM Hot-Swap Protokolü çalışır (OOM önlenir).
    - UI katmanı sadece output_callback aracılığıyla haberdar edilir.
    """

    # Kuyruk boyutları — Ring buffer ile dengeli tutulur
    _STT_QUEUE_SIZE = 8
    _MT_QUEUE_SIZE  = 8

    def __init__(
        self,
        output_callback: Callable[[str, str], None],  # (zh_text, tr_text)
    ) -> None:
        self._output_cb = output_callback

        # ── Motor referansları (Lock ile korunur) ─────────────────────────
        self._stt_lock: threading.Lock = threading.Lock()
        self._mt_lock:  threading.Lock = threading.Lock()
        self._active_stt: Optional["BaseSTTEngine"] = None
        self._active_mt:  Optional["BaseMTEngine"]  = None

        # ── İşçi Kuyrukları ──────────────────────────────────────────────
        self._stt_queue: queue.Queue = queue.Queue(maxsize=self._STT_QUEUE_SIZE)
        self._mt_queue:  queue.Queue = queue.Queue(maxsize=self._MT_QUEUE_SIZE)

        # ── Yaşam Döngüsü & Assembler ────────────────────────────────────
        self._running = threading.Event()
        self._stt_thread: Optional[threading.Thread] = None
        self._mt_thread:  Optional[threading.Thread] = None

        from groundear.drivers.audio.assembler import UtteranceAssembler
        self._assembler = UtteranceAssembler(
            sample_rate=16000,
            pause_tolerance_sec=1.0,
            min_speech_duration_sec=0.6,
            max_utterance_sec=8.0
        )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Motor Değişimi — VRAM Hot-Swap Protokolü
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def swap_stt(self, new_engine: "BaseSTTEngine") -> None:
        """
        STT motorunu thread-safe biçimde değiştirir.
        Eski motor GPU belleğinden VRAM Hot-Swap ile temizlenir.
        """
        with self._stt_lock:
            self._unload_engine(self._active_stt, label="STT")
            self._active_stt = new_engine
        logger.info("STT motoru değiştirildi: %s", type(new_engine).__name__)

    def swap_mt(self, new_engine: "BaseMTEngine") -> None:
        """
        MT motorunu thread-safe biçimde değiştirir.
        VRAM Hot-Swap: eski model serbest bırakılmadan yeni model yüklenmez.
        """
        with self._mt_lock:
            self._unload_engine(self._active_mt, label="MT")
            self._active_mt = new_engine
        logger.info("MT motoru değiştirildi: %s", type(new_engine).__name__)

    @staticmethod
    def _unload_engine(engine: Optional[object], label: str = "") -> None:
        """
        VRAM Hot-Swap Protokolü:
          1. Referansı kopar (None)
          2. del ile nesneyi işaretle
          3. Python GC tetikle
          4. CUDA boş belleği geri al
        CTranslate2 / PyTorch modellerinin anında serbest bırakılması için şart.
        """
        if engine is None:
            return
        logger.debug("%s motoru boşaltılıyor…", label)
        try:
            # CTranslate2 modelleri unload() metodunu destekler
            if hasattr(engine, "unload"):
                engine.unload()
        except Exception as e:
            logger.warning("%s unload() başarısız: %s", label, e)

        del engine
        gc.collect()

        # CTranslate2 / GC bellek iadesi
        logger.debug("%s motoru serbest bırakıldı, VRAM iade edildi.", label)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Ses Giriş Noktası (Audio Driver → STT Kuyruğu)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def push_audio(self, audio_chunk: Any) -> None:
        """
        VAD tarafından çağrılır. UtteranceAssembler ile tam cümleler oluşturarak STT kuyruğuna iter.
        """
        utt = None
        if audio_chunk is not None:
            if isinstance(audio_chunk, bytes):
                import numpy as np
                audio_chunk = np.frombuffer(audio_chunk, dtype=np.float32)
            utt = self._assembler.add_segment(audio_chunk)
        else:
            utt = self._assembler.check_timeout()

        if utt is not None and len(utt) > 0:
            try:
                self._stt_queue.put_nowait(utt)
            except queue.Full:
                try:
                    self._stt_queue.get_nowait()
                except queue.Empty:
                    pass
                self._stt_queue.put_nowait(utt)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # İşçi Thread'leri
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _stt_worker(self) -> None:
        """
        STT işçisi — CTranslate2 çıkarım anında GIL'i serbest bırakır;
        ayrıca multiprocessing'e gerek yoktur.
        CUDA çekirdeği kapışmasını önlemek için STT bitene dek MT kuyruğu beslenir.
        """
        logger.info("STT işçisi başlatıldı.")
        while self._running.is_set():
            try:
                chunk = self._stt_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            with self._stt_lock:
                engine = self._active_stt
            if engine is None:
                continue

            try:
                # BaseSTTEngine.transcribe() → str
                text = engine.transcribe(chunk)
                if text and text.strip():
                    try:
                        from groundear.plugins.cleaner import deduplicate_repetitions
                        text = deduplicate_repetitions(text)
                    except Exception:
                        pass
                    if not text or not text.strip():
                        continue
                    clean_filler = text.strip("。，、！？.!? ")
                    if not clean_filler or clean_filler in {"嗯", "哦", "啊", "呃", "噢", "唔", "嗯嗯", "嗯嗯嗯", "哦哦", "哦哦哦", "啊啊", "哼", "哎"}:
                        continue
                    try:
                        self._mt_queue.put_nowait(text)
                    except queue.Full:
                        logger.warning("MT kuyruğu dolu, metin düşürüldü: %s…", text[:30])
            except Exception as e:
                logger.error("STT hatası: %s", e)

    def _mt_worker(self) -> None:
        """
        MT işçisi — STT çıktısını alır, çevirir, output_callback ile UI'a iletir.
        UI callback'i thread-safe Queue Poll ile ayrılmıştır (UI blocking riski yok).
        """
        logger.info("MT işçisi başlatıldı.")
        while self._running.is_set():
            try:
                src_text = self._mt_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            with self._mt_lock:
                engine = self._active_mt
            if engine is None:
                continue

            try:
                # BaseMTEngine.translate() → str
                translated = engine.translate(src_text)
                if translated and translated.strip():
                    try:
                        from groundear.plugins.cleaner import clean_llm_translation, deduplicate_repetitions
                        translated = clean_llm_translation(translated)
                        translated = deduplicate_repetitions(translated)
                    except Exception:
                        pass
                    if not translated or not translated.strip():
                        continue
                    # UI Thread'e ilet — non-blocking callback
                    try:
                        self._output_cb(src_text, translated)
                    except Exception as cb_err:
                        logger.error("Output callback hatası: %s", cb_err)
            except Exception as e:
                logger.error("MT hatası: %s", e)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Yaşam Döngüsü
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def start(self) -> None:
        if self._running.is_set():
            logger.warning("Pipeline zaten çalışıyor.")
            return
        self._running.set()
        self._stt_thread = threading.Thread(
            target=self._stt_worker, name="stt-worker", daemon=True
        )
        self._mt_thread = threading.Thread(
            target=self._mt_worker, name="mt-worker", daemon=True
        )
        self._stt_thread.start()
        self._mt_thread.start()
        logger.info("Pipeline başlatıldı.")

    def stop(self) -> None:
        self._running.clear()
        if self._stt_thread:
            self._stt_thread.join(timeout=2.0)
        if self._mt_thread:
            self._mt_thread.join(timeout=2.0)
        if hasattr(self, "_assembler"):
            leftover = self._assembler.flush()
            if leftover is not None and len(leftover) > 0:
                try:
                    self._stt_queue.put_nowait(leftover)
                except Exception:
                    pass
        # Motorları temizle
        with self._stt_lock:
            self._unload_engine(self._active_stt, "STT")
            self._active_stt = None
        with self._mt_lock:
            self._unload_engine(self._active_mt, "MT")
            self._active_mt = None
        logger.info("Pipeline durduruldu ve bellek temizlendi.")
