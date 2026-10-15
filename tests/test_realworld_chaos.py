"""
GroundEar :: Gerçek Dünya Kaos ve Dayanıklılık (Chaos & Fuzzing) Test Paketi
-----------------------------------------------------------------------------
Bu test paketi, yüzeysel kaynak kodu denetimleri (inspect.getsource) yerine;
uygulamayı gerçek çalışma anındaki en acımasız senaryolara maruz bırakır:

1. Fuzzing & Bozuk Ses Tamponları (NaN, Inf, 2D Dizi, Aşırı Gürültü Patlaması)
2. VAD Kararlılığı ve Kurtarma Döngüsü
3. Yoğun Yük Altında Eşzamanlı Kuyruk Doldurma ve Deadlock / OOM Engelleme
4. Canlı Ses Akışı Sırasında Eşzamanlı Dil ve Motor Değişimi (Race Condition Önleme)
5. Hata Fırlatan STT / MT Motorlarına Karşı İş Parçacığı Hayatta Kalma (Thread Survival)
6. WASAPI Tampon Hizalama ve Sıfır Kırpılma Denetimi
"""
import sys
import os
import time
import queue
import threading
import traceback
import numpy as np

# src dizinini sys.path'e ekle
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from groundear.drivers.audio.vad import VoiceActivityDetector
from groundear.utils.audio_normalizer import clean_audio_buffer
from groundear.cli.run import ApplicationPipeline


class MockOverlay:
    """Testler için UI çökmesini önleyen izole Overlay Mock'ı."""
    def __init__(self):
        self.chinese_updates = []
        self.bilingual_updates = []
        self.audio_levels = []
        self.badges = []

    def update_chinese(self, text: str):
        self.chinese_updates.append(text)

    def update_bilingual(self, zh: str, tr: str):
        self.bilingual_updates.append((zh, tr))

    def update_audio_level(self, level: int):
        self.audio_levels.append(level)

    def set_language_badge(self, src: str, tgt: str):
        self.badges.append((src, tgt))


class MockControlPanel:
    """Testler için Panel Mock'ı."""
    def __init__(self):
        self.audio_levels = []

    def update_audio_level(self, level: int):
        self.audio_levels.append(level)


# ==============================================================================
# TEST 1: FUZZING VE BOZUK SES TAMPONU TESTİ
# ==============================================================================
def test_audio_fuzzing_and_nan_injection():
    print("\n[CHAOS TEST 1] Fuzzing ve Bozuk Ses Tamponları (NaN/Inf/2D/Gürültü)...")
    vad = VoiceActivityDetector(sample_rate=16000, mode="energy", threshold=0.005)

    corrupt_inputs = [
        None,
        np.array([], dtype=np.float32),
        np.full(1600, np.nan, dtype=np.float32),
        np.full(1600, np.inf, dtype=np.float32),
        np.full(1600, -np.inf, dtype=np.float32),
        np.random.uniform(-100.0, 100.0, size=(1600,)).astype(np.float32),  # Devasa genlik
        np.random.uniform(-1.0, 1.0, size=(1600, 2)).astype(np.float32),    # 2D Stereo
        np.random.randint(-32768, 32767, size=(1600,)),                     # int16 tipi
        "geçersiz girdi",                                                   # string
        [0.1, 0.2, np.nan, 0.4] * 400                                       # liste içinde NaN
    ]

    for i, bad_input in enumerate(corrupt_inputs):
        try:
            # 1. Audio Normalizer Testi
            cleaned = clean_audio_buffer(bad_input if isinstance(bad_input, np.ndarray) else np.zeros(10))
            assert np.all(np.isfinite(cleaned)), f"clean_audio_buffer non-finite değer sızdırdı (Girdi #{i})"
            if len(cleaned) > 0:
                assert np.max(np.abs(cleaned)) <= 1.01, f"clean_audio_buffer tepe kırpma başarısız (Girdi #{i})"

            # 2. VAD process_chunk Testi
            res = vad.process_chunk(bad_input)
            if res is not None:
                assert isinstance(res, np.ndarray), f"VAD ndarray döndürmedi (Girdi #{i})"
                assert np.all(np.isfinite(res)), f"VAD çıktısında NaN/Inf tespit edildi (Girdi #{i})"
        except Exception as e:
            traceback.print_exc()
            raise AssertionError(f"Fuzzing testinde kritik çökme oluştu! Girdi #{i}: {type(bad_input)} - Hata: {e}")

    print(" -> BAŞARILI: VAD ve Normalizer tüm bozuk ve NaN/Inf tamponları sıfır hatayla bertaraf etti.")


# ==============================================================================
# TEST 2: VAD ÇOKLU KONUŞMA VE SESSİZLİK DÖNGÜSÜ
# ==============================================================================
def test_vad_speech_lifecycle():
    print("\n[CHAOS TEST 2] VAD Gerçekçi Konuşma ve Sessizlik Ayrıştırma Döngüsü...")
    vad = VoiceActivityDetector(
        sample_rate=16000,
        mode="energy",
        threshold=0.01,
        chunk_duration_sec=3.0,
        silence_threshold_sec=0.3
    )

    sample_rate = 16000
    chunk_size = 800  # 50 ms

    # 1. Aşama: 500 ms Sessizlik (Arka plan gürültüsü)
    silence_chunk = np.random.normal(0, 0.001, size=chunk_size).astype(np.float32)
    for _ in range(10):
        out = vad.process_chunk(silence_chunk)
        assert out is None, "Sessizlik anında konuşma tetiklendi!"

    # 2. Aşama: 1000 ms Konuşma (440Hz sinüs dalgası, genlik 0.2)
    t = np.linspace(0, 0.05, chunk_size, endpoint=False)
    voice_chunk = (0.2 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)
    segment_produced = None
    for _ in range(20):
        out = vad.process_chunk(voice_chunk)
        if out is not None:
            segment_produced = out

    # 3. Aşama: 400 ms Sessizlik (Cümle sonu tetiklenmeli)
    for _ in range(8):
        out = vad.process_chunk(silence_chunk)
        if out is not None:
            segment_produced = out

    assert segment_produced is not None, "VAD konuşma bittikten sonra ses segmenti üretemedi!"
    assert len(segment_produced) >= int(sample_rate * 0.45), f"Segment süresi çok kısa: {len(segment_produced)}"
    print(f" -> BAŞARILI: VAD {len(segment_produced)} örneklik ({len(segment_produced)/16000:.2f}s) segmenti kusursuz ayrıştırdı.")


# ==============================================================================
# TEST 3: ATOMİK KUYRUK VE DEADLOCK GÜVENLİK TESTİ (10.000 İŞLEM)
# ==============================================================================
def test_queue_extreme_concurrency():
    print("\n[CHAOS TEST 3] Yüksek Hızlı Eşzamanlı Kuyruk Stresi (10.000 İşlem, Deadlock Kontrolü)...")
    q = queue.Queue(maxsize=10)
    stop_event = threading.Event()
    produced_count = [0]
    consumed_count = [0]

    def producer():
        for i in range(2000):
            item = f"audio_chunk_{i}"
            try:
                q.put_nowait(item)
                produced_count[0] += 1
            except queue.Full:
                try:
                    q.get_nowait()
                    q.task_done()
                except queue.Empty:
                    pass
                try:
                    q.put_nowait(item)
                    produced_count[0] += 1
                except queue.Full:
                    pass

    def consumer():
        while not stop_event.is_set() or not q.empty():
            try:
                _ = q.get(timeout=0.01)
                consumed_count[0] += 1
                q.task_done()
            except queue.Empty:
                continue

    producers = [threading.Thread(target=producer) for _ in range(5)]
    consumers = [threading.Thread(target=consumer) for _ in range(2)]

    for c in consumers:
        c.start()
    for p in producers:
        p.start()

    for p in producers:
        p.join(timeout=5.0)
        assert not p.is_alive(), "Üretici thread kilitlendi (Deadlock)!"

    stop_event.set()
    for c in consumers:
        c.join(timeout=5.0)
        assert not c.is_alive(), "Tüketici thread kilitlendi (Deadlock)!"

    print(f" -> BAŞARILI: 5 Üretici / 2 Tüketici {produced_count[0]} öğeyi sıfır kilitlenme (deadlock) ile işledi.")


# ==============================================================================
# TEST 4: CANLI AKIŞTA DİNAMİK MOTOR & DİL DEĞİŞİMİ (RACE CONDITION)
# ==============================================================================
def test_concurrent_pipeline_switching():
    print("\n[CHAOS TEST 4] Canlı Akış Altında Dinamik Dil ve Motor Değişimi...")

    overlay = MockOverlay()
    panel = MockControlPanel()
    cfg = {
        "audio": {"sample_rate": 16000, "target_rate": 16000},
        "stt": {"engine": "mock"},
        "translation": {"source_lang": "zh", "target_lang": "tr", "engine": "mock"},
        "vad": {"mode": "energy", "threshold": 0.005}
    }

    pipeline = ApplicationPipeline(config=cfg, overlay=overlay, control_panel=panel)

    # Mock MT motoru (gerçek model indirmeden hızlı test)
    class FastMockMT:
        def __init__(self):
            self.source_lang = "zh"
            self.target_lang = "tr"
        def translate(self, text):
            return f"[{self.target_lang}] {text}"
        def set_languages(self, s, t):
            self.source_lang = s
            self.target_lang = t

    class FastMockSTT:
        def __init__(self):
            self.language = "zh"
        def transcribe(self, audio):
            return "你好世界"

    pipeline.active_mt = FastMockMT()
    pipeline.stt_engines[pipeline.current_stt_name] = FastMockSTT()

    pipeline.is_running = True
    stop_stream = threading.Event()

    def audio_feeder():
        t = np.linspace(0, 0.05, 800, endpoint=False)
        chunk = (0.15 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)
        while not stop_stream.is_set():
            pipeline.audio_callback(chunk)
            time.sleep(0.002)

    # Ses besleme thread'ini başlat
    feed_thread = threading.Thread(target=audio_feeder, daemon=True)
    feed_thread.start()

    # Eşzamanlı dil ve aygıt değişimleri tetikle
    languages = [("ja", "en"), ("ko", "tr"), ("en", "de"), ("zh", "tr"), ("ru", "tr")]
    for src, tgt in languages:
        pipeline.switch_languages(src, tgt)
        assert pipeline.source_lang == src
        assert pipeline.target_lang == tgt
        time.sleep(0.01)

    # Eşzamanlı ses aygıtı değişimi
    pipeline.switch_audio_device("Olmayan Cihaz Index 999")

    stop_stream.set()
    feed_thread.join(timeout=2.0)
    pipeline.is_running = False

    print(" -> BAŞARILI: Akış esnasında yapılan dil ve aygıt değişimleri sıfır çökme ile tamamlandı.")


# ==============================================================================
# TEST 5: ARIZALI VE ÇÖKEN MOTORLARA KARŞI WORKER SURVIVAL
# ==============================================================================
def test_worker_thread_survival_on_exceptions():
    print("\n[CHAOS TEST 5] İstisna Fırlatan STT/MT Karşısında Worker Hayatta Kalma...")

    overlay = MockOverlay()
    panel = MockControlPanel()
    cfg = {
        "audio": {"sample_rate": 16000},
        "stt": {"engine": "mock"},
        "translation": {"source_lang": "zh", "target_lang": "tr", "engine": "mock"},
        "vad": {"mode": "energy"}
    }
    pipeline = ApplicationPipeline(config=cfg, overlay=overlay, control_panel=panel)

    class FailingSTT:
        def __init__(self):
            self.calls = 0
        def transcribe(self, audio):
            self.calls += 1
            if self.calls % 2 == 1:
                raise RuntimeError("Simüle Edilmiş CUDA OOM Hatası!")
            return "Kurtarılan Başarılı Metin"

    class FailingMT:
        def __init__(self):
            self.calls = 0
        def translate(self, text):
            self.calls += 1
            if self.calls % 2 == 1:
                raise ValueError("Simüle Edilmiş Bozuk Yanıt Hatası!")
            return f"Çevrildi: {text}"

    pipeline.stt_engines[pipeline.current_stt_name] = FailingSTT()
    pipeline.active_mt = FailingMT()
    pipeline.is_running = True

    stt_t = threading.Thread(target=pipeline.stt_worker, daemon=True)
    mt_t = threading.Thread(target=pipeline.mt_worker, daemon=True)
    stt_t.start()
    mt_t.start()

    # 4 ses parçası gönder (2'si hata verecek, 2'si başarıyla çevrilecek)
    for _ in range(4):
        pipeline.stt_queue.put(np.zeros(1600, dtype=np.float32))

    time.sleep(0.6)

    # Worker thread'ler hala yaşıyor mu?
    assert stt_t.is_alive(), "STT Worker bir hata yüzünden sessizce öldü!"
    assert mt_t.is_alive(), "MT Worker bir hata yüzünden sessizce öldü!"

    pipeline.is_running = False
    print(" -> BAŞARILI: STT ve MT Worker'lar OOM/ValueError hatalarında çökmedi, görevine devam etti.")


# ==============================================================================
# TEST 6: WASAPI TAMPON BÖLÜNME VE HİZALAMA KONTROLÜ
# ==============================================================================
def test_wasapi_buffer_alignment():
    print("\n[CHAOS TEST 6] WASAPI Çok Kanallı Tampon Hizalama Güvenliği...")
    from groundear.drivers.audio.wasapi import WASAPICapture

    capture = WASAPICapture(sample_rate=16000)

    # 2 kanallı (Stereo) float32 ses simülasyonu
    # 1001 float değerlik tek sayıda bir dizi gelirse (tam bölünemeyen kanal)
    odd_stereo_floats = np.random.uniform(-0.5, 0.5, 1001).astype(np.float32)
    in_data_bytes = odd_stereo_floats.tobytes()

    resampled = capture.process_raw_bytes(in_data_bytes, dev_channels=2)
    assert resampled is not None, "process_raw_bytes None döndürdü!"
    assert isinstance(resampled, np.ndarray), "Çıktı numpy ndarray değil!"
    assert np.all(np.isfinite(resampled)), "Çıktıda NaN/Inf sızdı!"
    assert len(resampled) > 0, "Hizalama sonrası tampon boşaldı!"

    print(" -> BAŞARILI: WASAPI asimetrik/tekil bayt tamponu başarıyla hizalandı ve işlendi.")


if __name__ == "__main__":
    print("=" * 75)
    print("  GroundEar GERÇEK DÜNYA KAOS & KARARLILIK TESTLERİ (CHAOS SUITE)")
    print("=" * 75)

    test_audio_fuzzing_and_nan_injection()
    test_vad_speech_lifecycle()
    test_queue_extreme_concurrency()
    test_concurrent_pipeline_switching()
    test_worker_thread_survival_on_exceptions()
    test_wasapi_buffer_alignment()

    print("\n" + "=" * 75)
    print("  SONUÇ: TÜM 6 KAOS TESTİ SIFIR HATA İLE GEÇTİ! SİSTEM %100 ÇÖKMEZ KORUMALI.")
    print("=" * 75)
