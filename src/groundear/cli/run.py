"""
GroundEar :: CLI Run Giriş Noktası (PySide6 Canlı Altyazı Yöneticisi)
"""
import sys
import os
import time
import importlib.util
import yaml
import queue
import threading
import numpy as np
from pathlib import Path
from typing import Optional, Any

# Windows terminal UTF-8 desteği
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Windows CUDA ve cuDNN DLL yollarını işletim sistemine tanıt
if sys.platform == "win32":
    try:
        from groundear.utils.cuda_setup import setup_cuda_dlls
        setup_cuda_dlls()
    except Exception:
        pass

# Linux Wayland / X11 platform bayrağı
if sys.platform.startswith("linux"):
    os.environ.setdefault("QT_QPA_PLATFORM", "wayland;xcb")

from groundear.utils.logger import get_logger, collect_system_diagnostics
logger = get_logger()

from groundear.ui.overlay import ControlPanel, SubtitleOverlay, QApplication, HAS_GUI
from groundear.ui.i18n import t

if sys.platform == "win32":
    from groundear.drivers.audio.wasapi import WASAPICapture as AudioCapture
else:
    from groundear.drivers.audio.linux_cascade import LinuxAudioCascade as AudioCapture


def _deep_merge_dict(source: dict, destination: dict) -> dict:
    """destination sözlüğünü source (varsayılan) ile derinlemesine tamamlar."""
    for key, value in source.items():
        if isinstance(value, dict):
            node = destination.setdefault(key, {})
            if isinstance(node, dict):
                _deep_merge_dict(value, node)
        else:
            destination.setdefault(key, value)
    return destination


def load_config(config_path: Optional[str] = None) -> dict:
    default_config: dict = {
        "audio": {"driver": "auto", "sample_rate": 48000, "target_rate": 16000, "channels": 2},
        "vad": {"mode": "energy", "threshold": 0.005, "silence_threshold_sec": 0.75, "chunk_duration_sec": 4.5},
        "segmentation": {"preset": "donghua"},
        "translation": {"source_lang": "zh", "target_lang": "tr", "engine": "nllb_ct2_1.3b"},
        "stt": {"engine": "sensevoice"},
        "engines": {"force_stt": "", "force_mt": "", "force_device": ""},
        "models": {"stt_dir": "models/stt", "mt_dir": "models/mt", "vad_dir": "models/vad"},
        "ui": {"font_size": 22, "bg_opacity": 0.75}
    }

    if config_path is None:
        if getattr(sys, "frozen", False):
            candidates = [
                Path(sys.executable).parent / "config.yaml",
                Path.cwd() / "config.yaml",
                Path(getattr(sys, "_MEIPASS", "")) / "config.yaml"
            ]
            for c in candidates:
                if c.exists():
                    config_path = str(c)
                    break

        if config_path is None:
            # Repo kökü / config.yaml
            root_cfg = Path(__file__).resolve().parent.parent.parent.parent / "config.yaml"
            if root_cfg.exists():
                config_path = str(root_cfg)
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
                config_path = os.path.join(base_dir, "config.yaml")

    user_config = {}
    if config_path and os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                user_config = yaml.safe_load(f) or {}
        except Exception:
            user_config = {}

    return _deep_merge_dict(default_config, user_config)


class ApplicationPipeline:
    """
    GroundEar Çekirdek Boru Hattı — STT, MT, VAD ve Ses döngüsünü koordine eder.
    """

    def __init__(self, config: dict, overlay: SubtitleOverlay, control_panel: ControlPanel):
        self.config = config
        self.overlay = overlay
        self.control_panel = control_panel

        # Dil Çifti Başlangıç Değerleri
        src_init = config.get("translation", {}).get("source_lang", "zh")
        tgt_init = config.get("translation", {}).get("target_lang", "tr")
        if control_panel and hasattr(control_panel, "combo_src_lang"):
            src_init = control_panel.combo_src_lang.currentData() or src_init
        if control_panel and hasattr(control_panel, "combo_tgt_lang"):
            tgt_init = control_panel.combo_tgt_lang.currentData() or tgt_init

        self.source_lang = src_init
        self.target_lang = tgt_init
        if self.overlay is not None and hasattr(self.overlay, "set_language_badge"):
            self.overlay.set_language_badge(self.source_lang, self.target_lang)

        self.stt_queue = queue.Queue(maxsize=15)
        self.mt_queue = queue.Queue(maxsize=10)

        # 1. VAD (Akustik Enerji / Silero VAD)
        from groundear.drivers.audio.vad import VoiceActivityDetector
        vad_cfg = config.get("vad", {})
        vad_mode = vad_cfg.get("mode", "energy")
        vad_profile = None
        if control_panel and hasattr(control_panel, "combo_vad_profile"):
            vad_profile = control_panel.combo_vad_profile.currentData()
        if not vad_profile:
            vad_profile = vad_cfg.get("profile", "music_anime")
        vad_thresh = vad_cfg.get("threshold", 0.005 if vad_mode == "energy" else 0.35)
        chunk_dur = vad_cfg.get("chunk_duration_sec", 4.5)
        silence_dur = vad_cfg.get("silence_threshold_sec", 0.75)
        self.vad = VoiceActivityDetector(
            sample_rate=config.get("audio", {}).get("target_rate", 16000),
            mode=vad_mode,
            threshold=vad_thresh,
            chunk_duration_sec=chunk_dur,
            silence_threshold_sec=silence_dur,
            profile=vad_profile
        )

        # 1.b. Utterance Assembler (2026 Mimarisi — Tam Cümle Bütünlüğü)
        from groundear.drivers.audio.assembler import UtteranceAssembler
        target_rate = config.get("audio", {}).get("target_rate", 16000)
        self.assembler = UtteranceAssembler(
            sample_rate=target_rate,
            pause_tolerance_sec=vad_cfg.get("pause_tolerance_sec", 1.0),
            min_speech_duration_sec=vad_cfg.get("min_speech_duration_sec", 0.25),
            max_utterance_sec=vad_cfg.get("max_utterance_sec", 8.0),
        )

        # 1.c. Segmentasyon Sürücüsü (Semantik Cümle Sınırları & Dil Profili)
        from groundear.drivers.segment.auto_detect import get_segmenter
        seg_cfg = config.get("segmentation", {})
        self.segmenter = get_segmenter(seg_cfg.get("preset", "donghua"))

        # 1.d. Modüler Terim Sözlüğü (Glossary Engine)
        from groundear.plugins.glossary_engine import build_engine_from_config
        from groundear.plugins import cleaner
        cleaner._ACTIVE_GLOSSARY_ENGINE = build_engine_from_config(config)

        # 2. STT Motoru (Arka Planda Yüklenecek)
        self.stt_lock = threading.Lock()
        self.stt_engines = {}
        stt_data = control_panel.combo_stt.currentData() if (control_panel and hasattr(control_panel, "combo_stt")) else None
        if stt_data and stt_data != "__add_stt__":
            self.current_stt_name = stt_data
        else:
            self.current_stt_name = config.get("stt", {}).get("engine", "whisper")

        # 3. MT Motoru (Arka Planda Yüklenecek)
        self.mt_lock = threading.Lock()
        self.qwen_engine = None
        self.nllb_1_3b_engine = None
        self.nllb_600m_engine = None
        self.active_mt = None
        mt_data = control_panel.combo_engines.currentData() if (control_panel and hasattr(control_panel, "combo_engines")) else None
        if mt_data and mt_data != "__add_mt__":
            self.current_engine_name = mt_data
        else:
            self.current_engine_name = config.get("translation", {}).get("engine", "nllb_ct2_1.3b")

        # 4. Ses Sürücüsü (STT ve VAD motorları strictly 16000 Hz bekler)
        target_rate = config.get("audio", {}).get("target_rate", 16000)
        self.audio_backend = AudioCapture(sample_rate=target_rate)

        # 5. Akustik Vokal EQ Parlatma DSP Filtresi (İzole ve bağımsız)
        try:
            from groundear.drivers.audio.vocal_eq import VocalEqualizer
            self.vocal_eq = VocalEqualizer(sample_rate=target_rate)
        except Exception:
            self.vocal_eq = None
        self.is_vocal_eq_active = False

        # 6. Akıllı Metin Dikişi (Text-Level Fuzzy Stitching)
        try:
            from groundear.plugins.text_stitcher import TextStitcher
            self.text_stitcher = TextStitcher()
        except Exception:
            self.text_stitcher = None
        self.is_text_stitch_active = False
        self.is_beam_search_active = False

        self.is_running = False
        self.models_loaded = False
        self.model_load_error: Optional[str] = None
        self._model_loading = False
        self._last_vu_time = 0.0

    def _async_load_models(self):
        """Ağır yapay zeka modellerini arka planda yükler, UI donmasını önler."""
        try:
            logger.info("[Pipeline] Modeller arka planda yükleniyor...")
            missing = self._preflight_selected_engines()
            if missing:
                raise RuntimeError("Eksik kurulum: " + "; ".join(missing))
            if hasattr(self.overlay, "update_status"):
                self.overlay.update_status(t("status_stt_prep"), "#f39c12")

            if not self._init_stt_engine(self.current_stt_name):
                raise RuntimeError(f"STT motoru başlatılamadı: {self.current_stt_name}")

            if hasattr(self.overlay, "update_status"):
                self.overlay.update_status(t("status_mt_prep"), "#f39c12")

            if not self._init_mt_engine(self.current_engine_name):
                raise RuntimeError(f"Çeviri motoru başlatılamadı: {self.current_engine_name}")

            self.models_loaded = True
            if hasattr(self.overlay, "update_status"):
                self.overlay.update_status(t("status_live"), "#00d2d3")
            logger.info("[Pipeline] Tüm yapay zeka modelleri başarıyla yüklendi!")
            return True
        except Exception as e:
            self.models_loaded = False
            self.model_load_error = str(e)
            logger.error(f"[Pipeline] Arka plan model yükleme hatası: {e}", exc_info=True)
            if hasattr(self.overlay, "update_status"):
                self.overlay.update_status(t("status_model_error"), "#e74c3c", detail=str(e))
            return False
        finally:
            self._model_loading = False

    def _preflight_selected_engines(self) -> list[str]:
        """Seçili yerel motorların temel paket ve model dosyalarını denetler."""
        from groundear.core.model_manager import get_model_path

        missing: list[str] = []
        stt_key = (self.current_stt_name or "").lower().strip()
        if not stt_key or stt_key == "__add_stt__":
            missing.append("Ses Tanıma (STT) için lütfen bir model seçin")
        elif stt_key == "sensevoice":
            if importlib.util.find_spec("sherpa_onnx") is None:
                missing.append("SenseVoice için sherpa-onnx paketi")
            stt_dir = get_model_path("stt", "sensevoice")
            if not ((stt_dir / "model.int8.onnx").is_file() and (stt_dir / "tokens.txt").is_file()):
                missing.append(f"SenseVoice model dosyaları ({stt_dir})")
        elif "parakeet" in stt_key:
            if importlib.util.find_spec("sherpa_onnx") is None:
                missing.append("Parakeet için sherpa-onnx paketi")
            stt_dir = get_model_path("stt", "parakeet-tdt-0.6b-v2")
            if not ((stt_dir / "encoder.int8.onnx").is_file() and (stt_dir / "decoder.int8.onnx").is_file()):
                missing.append(f"Parakeet model dosyaları ({stt_dir})")

        mt_key = (self.current_engine_name or "").lower().strip()
        if not mt_key or mt_key == "__add_mt__":
            missing.append("Çeviri (MT) için lütfen bir model seçin")
        elif not mt_key.startswith("ollama:") and mt_key not in {"custom_api", "qwen"}:
            for package in ("ctranslate2", "transformers", "sentencepiece"):
                if importlib.util.find_spec(package) is None:
                    missing.append(f"çeviri için {package} paketi")
            mt_dir = get_model_path("mt", self.current_engine_name)
            if not (mt_dir / "model.bin").is_file():
                missing.append(f"çeviri modeli ({mt_dir})")
        return missing

    def _init_stt_engine(self, engine_name: str):
        engine_key = engine_name.lower().strip()
        if engine_key in ("mock", "dummy", "none"):
            self.current_stt_name = engine_key
            return True
        with self.stt_lock:
            if hasattr(self, "current_stt_name") and self.current_stt_name == engine_key and engine_key in self.stt_engines:
                return self._engine_is_ready(self.stt_engines[engine_key])
            try:
                if hasattr(self, "current_stt_name") and self.current_stt_name and self.current_stt_name != engine_key:
                    if self.current_stt_name in self.stt_engines:
                        old_eng = self.stt_engines.pop(self.current_stt_name)
                        if hasattr(old_eng, "unload"):
                            old_eng.unload()
                        del old_eng
                        import gc
                        gc.collect()
                        try:
                            import torch
                            if torch.cuda.is_available():
                                torch.cuda.empty_cache()
                        except Exception:
                            pass
                        logger.info(f"[Pipeline] Eski STT motoru ({self.current_stt_name}) tahliye edildi.")

                if engine_key not in self.stt_engines:
                    logger.info(f"[Pipeline] STT motoru yükleniyor: {engine_key}...")
                    from groundear.core.languages import resolve_whisper_code
                    whisper_lang = resolve_whisper_code(self.source_lang)
                    if "turbo" in engine_key:
                        from groundear.drivers.stt.whisper_engine import WhisperTurboSTT
                        self.stt_engines[engine_key] = WhisperTurboSTT(language=whisper_lang, config=self.config)
                    elif "qwen" in engine_key:
                        from groundear.drivers.stt.qwen3_asr_engine import Qwen3ASR
                        self.stt_engines[engine_key] = Qwen3ASR(language=whisper_lang, config=self.config)
                    elif "paraformer" in engine_key:
                        from groundear.drivers.stt.paraformer_engine import ParaformerSTT
                        self.stt_engines[engine_key] = ParaformerSTT(language="zh", config=self.config)
                    elif "firered" in engine_key:
                        from groundear.drivers.stt.firered_engine import FireRedASRSTT
                        self.stt_engines[engine_key] = FireRedASRSTT(language="zh", config=self.config)
                    elif "parakeet" in engine_key:
                        from groundear.drivers.stt.parakeet_engine import ParakeetTDTSTT
                        use_cuda = "gpu" in engine_key or "cuda" in engine_key
                        self.stt_engines[engine_key] = ParakeetTDTSTT(
                            language="en",
                            config=self.config,
                            device="cuda" if use_cuda else "cpu",
                            decoding_method="modified_beam_search" if self.is_beam_search_active else "greedy_search",
                            max_active_paths=4,
                        )
                    elif "whisper" in engine_key:
                        from groundear.drivers.stt.whisper_engine import WhisperSTT
                        self.stt_engines[engine_key] = WhisperSTT(language=whisper_lang, config=self.config)
                    else:
                        from groundear.drivers.stt.sensevoice_engine import SenseVoiceSTT
                        self.stt_engines[engine_key] = SenseVoiceSTT(language=self.source_lang, config=self.config)
                self.current_stt_name = engine_key
                if not self._engine_is_ready(self.stt_engines.get(engine_key)):
                    raise RuntimeError("motor hazır bir tanıyıcı oluşturamadı")
                logger.info(f"[Pipeline] STT motoru ({engine_key}) başarıyla hazır!")
                return True
            except Exception as e:
                logger.error(f"[Pipeline] STT motoru ({engine_name}) başlatılırken hata: {e}", exc_info=True)
                return False

    def _init_mt_engine(self, engine_name: str):
        engine_key = engine_name.lower().strip()
        if engine_key in ("mock", "dummy", "none"):
            self.current_engine_name = engine_name
            return True
        with self.mt_lock:
            if hasattr(self, "active_mt") and self.active_mt is not None and getattr(self.active_mt, "model_name", None) == engine_name:
                return self._engine_is_ready(self.active_mt)
            try:
                # Önceki motorun VRAM'ini temizle
                if hasattr(self, "active_mt") and self.active_mt and hasattr(self.active_mt, "unload"):
                    try:
                        self.active_mt.unload()
                    except Exception:
                        pass

                if engine_name.startswith("ollama:"):
                    from groundear.drivers.mt.qwen_engine import QwenTranslator
                    model_name = engine_name.split("ollama:", 1)[1]
                    logger.info(f"[Pipeline] Dinamik Ollama modeli seçildi: {model_name}")
                    self.active_mt = QwenTranslator(
                        model_name=model_name,
                        source_lang=self.source_lang,
                        target_lang=self.target_lang,
                        config=self.config
                    )
                elif engine_key in ("custom_api", "qwen_api"):
                    from groundear.drivers.mt.qwen_engine import QwenTranslator
                    if self.qwen_engine is None:
                        self.qwen_engine = QwenTranslator(
                            source_lang=self.source_lang,
                            target_lang=self.target_lang,
                            config=self.config
                        )
                    else:
                        self.qwen_engine.set_languages(self.source_lang, self.target_lang)
                    self.active_mt = self.qwen_engine
                elif "qwen" in engine_key and not engine_key.startswith("ollama:"):
                    # Qwen2.5 CTranslate2 Decoder-Only Generator Motoru
                    from groundear.drivers.mt.qwen25_ct2_engine import Qwen25CT2Translator
                    logger.info(f"[Pipeline] Qwen2.5 CT2 Decoder-Only motoru yükleniyor: {engine_name}...")
                    size = "0.5b" if "0.5b" in engine_key else "1.5b"
                    self.active_mt = Qwen25CT2Translator(
                        source_lang=self.source_lang,
                        target_lang=self.target_lang,
                        model_size=size,
                        config=self.config
                    )
                else:
                    # Dinamik Evrensel CTranslate2 Motoru (MADLAD, NLLB, cevirenmodel2.7b vb.)
                    from groundear.drivers.mt.universal_ct2 import UniversalCT2Translator
                    logger.info(f"[Pipeline] Evrensel CT2 çeviri motoru yükleniyor: {engine_name}...")
                    self.active_mt = UniversalCT2Translator(
                        model_name=engine_name,
                        source_lang=self.source_lang,
                        target_lang=self.target_lang,
                        config=self.config
                    )
                self.current_engine_name = engine_name
                if not self._engine_is_ready(self.active_mt):
                    raise RuntimeError("motor hazır bir çevirici oluşturamadı")
                logger.info(f"[Pipeline] Çeviri motoru ({engine_name}) başarıyla hazır!")
                return True
            except Exception as e:
                logger.error(f"[Pipeline] Çeviri motoru ({engine_name}) başlatılırken hata: {e}", exc_info=True)
                return False

    @staticmethod
    def _engine_is_ready(engine: Any) -> bool:
        """Sürücülerin sessiz başlangıç hatalarını ortak biçimde algılar."""
        if engine is None:
            return False
        if hasattr(engine, "recognizer"):
            return engine.recognizer is not None
        if hasattr(engine, "translator"):
            return engine.translator is not None
        if hasattr(engine, "generator"):
            return engine.generator is not None
        return True

    def switch_languages(self, source_lang: str, target_lang: str):
        """Kullanıcı arayüzünden seçilen dilleri dinamik günceller."""
        self.source_lang = source_lang
        self.target_lang = target_lang
        logger.info(f"[Pipeline] Diller güncellendi: {source_lang} ➔ {target_lang}")
        if hasattr(self, "segmenter") and self.segmenter is not None:
            if source_lang in ("zh", "ja", "ko"):
                from groundear.drivers.segment.cjk_segment import CJKSegmenter
                self.segmenter = CJKSegmenter()
            else:
                from groundear.drivers.segment.latin_segment import LatinSegmenter
                self.segmenter = LatinSegmenter()
        if hasattr(self, "active_mt") and self.active_mt is not None:
            if hasattr(self.active_mt, "set_languages"):
                try:
                    self.active_mt.set_languages(source_lang, target_lang)
                except Exception as e:
                    logger.warning(f"[Pipeline] MT motoru dilleri güncellenemedi: {e}")
            else:
                threading.Thread(target=self._init_mt_engine, args=(self.current_engine_name,), daemon=True).start()

    def switch_translation_engine(self, engine_name: str):
        if not engine_name or engine_name == "__add_mt__":
            return
        self.current_engine_name = engine_name
        if not self.models_loaded:
            if hasattr(self.overlay, "update_status"):
                self.overlay.update_status(t("status_ready_press_start"), "#0A84FF")
            return
        threading.Thread(target=self._init_mt_engine, args=(engine_name,), daemon=True).start()

    def switch_stt_engine(self, engine_name: str):
        if not engine_name or engine_name == "__add_stt__":
            return
        self.current_stt_name = engine_name.lower().strip()
        if not self.models_loaded:
            if hasattr(self.overlay, "update_status"):
                self.overlay.update_status(t("status_ready_press_start"), "#3498db")
            return
        threading.Thread(target=self._init_stt_engine, args=(engine_name,), daemon=True).start()

    def switch_audio_device(self, device_name_or_index: Any):
        try:
            if hasattr(self.audio_backend, "set_device"):
                self.audio_backend.set_device(device_name_or_index or None)
            elif hasattr(self.audio_backend, "switch_device"):
                self.audio_backend.switch_device(device_name_or_index)
        except Exception as e:
            logger.error(f"[Pipeline] Ses aygıtı değiştirilirken hata: {e}")

    def switch_vad_profile(self, profile_name: str):
        """Kullanıcı arayüzünden seçilen VAD algılama moduna çalışma anında canlı geçer."""
        if not profile_name:
            return
        try:
            if hasattr(self, "vad") and self.vad:
                self.vad.set_profile(profile_name)
                logger.info(f"[Pipeline] VAD algılama profili çalışma anında güncellendi: {profile_name}")
            if hasattr(self, "assembler") and self.assembler:
                prof_lower = profile_name.lower()
                if "game" in prof_lower or "fast" in prof_lower:
                    self.assembler.pause_tolerance_sec = 0.6
                else:
                    self.assembler.pause_tolerance_sec = 1.0
        except Exception as e:
            logger.error(f"[Pipeline] VAD profili güncellenirken hata: {e}")

    def toggle_music_mode(self, enabled: bool):
        """Deneysel Müzik / Şarkı Modunu açıp kapatır."""
        try:
            if hasattr(self, "vad") and self.vad:
                self.vad.set_music_mode(enabled)
                logger.info(f"[Pipeline] Müzik modu güncellendi: {'AÇIK' if enabled else 'KAPALI'}")
        except Exception as e:
            logger.error(f"[Pipeline] Müzik modu güncellenirken hata: {e}")

    def toggle_vocal_eq(self, enabled: bool):
        """Vokal EQ Parlatma filtresini açıp kapatır."""
        self.is_vocal_eq_active = bool(enabled)
        if self.vocal_eq is not None:
            self.vocal_eq.reset()
        logger.info(f"[Pipeline] Vokal EQ Parlatma filtresi: {'AÇIK' if self.is_vocal_eq_active else 'KAPALI'}")

    def toggle_text_stitch(self, enabled: bool):
        """Akıllı Metin Dikişi filtresini açıp kapatır."""
        self.is_text_stitch_active = bool(enabled)
        if self.text_stitcher is not None:
            self.text_stitcher.reset()
        logger.info(f"[Pipeline] Akıllı Metin Dikişi: {'AÇIK' if self.is_text_stitch_active else 'KAPALI'}")

    def toggle_beam_search(self, enabled: bool):
        """Parakeet Beam Search modunu açıp kapatır."""
        self.is_beam_search_active = bool(enabled)
        with self.stt_lock:
            stt_engine = self.stt_engines.get(self.current_stt_name)
            if stt_engine and hasattr(stt_engine, "set_beam_search"):
                stt_engine.set_beam_search(enabled=self.is_beam_search_active, paths=4)
        logger.info(f"[Pipeline] Parakeet Beam Search: {'AÇIK (4 Yol)' if self.is_beam_search_active else 'KAPALI (Greedy)'}")

    def audio_callback(self, audio_chunk: np.ndarray):
        if not self.is_running:
            return

        try:
            # 0. Güvenli Dijital Ön Kazanç (Read-Only AGC - Sadece Yapay Zeka Tensörleri İçin)
            # Tarayıcı ve medya oynatıcı sesleri bazen çok kısık kalır ve VAD bunu sessizlik sanabilir.
            # GroundEar'ın ses çıkış kanalı olmadığı için kulaklığa hiçbir şey iletilmez (kulak patlamaz).
            proc_chunk = audio_chunk
            is_music_mode = getattr(self.vad, "music_mode", False)
            if not is_music_mode and proc_chunk is not None and len(proc_chunk) > 0:
                peak = float(np.max(np.abs(proc_chunk)))
                if 0.005 < peak < 0.25:
                    gain = min(3.0, 0.70 / peak)
                    proc_chunk = proc_chunk * gain

            # 0.1. Akustik Vokal EQ Parlatma (0ms Gecikmeli DSP Filtresi - Sadece Seçiliyken Devrede)
            if self.is_vocal_eq_active and self.vocal_eq is not None and proc_chunk is not None and len(proc_chunk) > 0:
                proc_chunk = self.vocal_eq.process(proc_chunk)

            # 1. Canlı Ses Seviyesi İndikatörü (VU Metre - 65ms Throttling)
            if proc_chunk is not None and len(proc_chunk) > 0:
                now = time.time()
                if now - self._last_vu_time > 0.065:
                    self._last_vu_time = now
                    rms = float(np.sqrt(np.mean(np.square(proc_chunk))))
                    if not np.isfinite(rms):
                        rms = 0.0
                    # 0.0015 altı oda gürültüsü; 0.05 tepe ses seviyesi
                    if rms < 0.0015:
                        level_pct = 0
                    else:
                        level_pct = int(min(100, max(0, (rms / 0.045) * 100)))

                    if hasattr(self, "control_panel") and self.control_panel is not None:
                        self.control_panel.update_audio_level(level_pct)
                    if hasattr(self, "overlay") and self.overlay is not None:
                        self.overlay.update_audio_level(level_pct)

            # 2. VAD Konuşma Ayrıştırma
            speech_segment = self.vad.process_chunk(proc_chunk)
            utterance = None

            if self.vad.mode in ("silero", "hybrid"):
                # Silero VAD v5 saf nöral modeldir, cümle sonunu (0.45s-0.75s) kendisi tespit eder.
                # Segment çıktığı an gecikmesiz olarak doğrudan STT kuyruğuna verilir.
                if speech_segment is not None and len(speech_segment) >= int(self.vad.sample_rate * 0.20):
                    utterance = speech_segment
            else:
                # Akustik Enerji (RMS) modu için Utterance Assembler ile cümle birleştirme
                if speech_segment is not None and len(speech_segment) > 0:
                    utterance = self.assembler.add_segment(speech_segment)
                else:
                    utterance = self.assembler.check_timeout()

            if utterance is not None and len(utterance) > 0:
                try:
                    self.stt_queue.put_nowait(utterance)
                except queue.Full:
                    try:
                        self.stt_queue.get_nowait()
                    except queue.Empty:
                        pass
                    self.stt_queue.put_nowait(utterance)
        except Exception as e:
            logger.debug(f"[Pipeline Audio Callback Exception]: {e}")

    def stt_worker(self):
        while self.is_running:
            try:
                audio_data = self.stt_queue.get(timeout=0.2)
            except queue.Empty:
                continue

            num_popped = 1
            try:
                # Adaptif Cümle Birleştirme (Adaptive Batch Merge):
                # Arka arkaya hızlı konuşulduğunda veya STT motoru meşgulken stt_queue içinde
                # 1'den fazla cümle birikirse; cümleleri çöpe ATMIYORUZ (sıfır diyalog kaybı).
                # Bekleyen 1-2 cümleyi aralarına 150ms doğal duraklama (sessizlik) koyarak
                # tek bir ses bloğunda birleştiriyoruz. STT motoru bu birleşik cümleyi tek seferde
                # çözer ve kuyruk birikmesini ("lag/kasma") anında sıfırlar!
                merged_chunks = [audio_data]
                while len(merged_chunks) < 3 and not self.stt_queue.empty():
                    try:
                        extra_audio = self.stt_queue.get_nowait()
                        merged_chunks.append(extra_audio)
                        num_popped += 1
                    except queue.Empty:
                        break

                if len(merged_chunks) > 1:
                    pause_gap = np.zeros(int(16000 * 0.15), dtype=np.float32)  # 150ms nefes boşluğu
                    parts = []
                    for i, chunk in enumerate(merged_chunks):
                        if i > 0:
                            parts.append(pause_gap)
                        parts.append(chunk)
                    audio_data = np.concatenate(parts)
                    logger.info(f"[STT Queue] {len(merged_chunks)} birikmiş cümle birleştirildi ({len(audio_data)/16000:.2f}s ses).")

                with self.stt_lock:
                    stt_engine = self.stt_engines.get(self.current_stt_name)
                if not stt_engine:
                    continue

                text = stt_engine.transcribe(audio_data)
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

                    # 1.5. Akıllı Metin Dikişi (Örtüşen parçalardaki kelime tekrarı ve bölünmeleri birleştir)
                    if self.is_text_stitch_active and self.text_stitcher is not None:
                        stitched = self.text_stitcher.feed(text)
                        if stitched:
                            text = stitched

                    # Semantik Cümle Sonu / Karakter Tavanı Denetimi
                    if hasattr(self, "segmenter") and self.segmenter is not None:
                        is_bound = self.segmenter.is_sentence_boundary(text)
                        logger.debug(f"[Segmenter ({self.segmenter.__class__.__name__})] Sınır: {is_bound} | Metin: {text[:25]}")

                    logger.info(f"[STT ({self.current_stt_name})]: {text}")
                    self.overlay.update_chinese(text)
                    try:
                        self.mt_queue.put_nowait(text)
                    except queue.Full:
                        try:
                            self.mt_queue.get_nowait()
                        except queue.Empty:
                            pass
                        self.mt_queue.put_nowait(text)
            except Exception as e:
                logger.error(f"[STT Worker Error]: {e}", exc_info=True)
            finally:
                for _ in range(num_popped):
                    self.stt_queue.task_done()

    def mt_worker(self):
        while self.is_running:
            try:
                zh_text = self.mt_queue.get(timeout=0.2)
            except queue.Empty:
                continue

            try:
                with self.mt_lock:
                    active_mt = self.active_mt
                if not active_mt:
                    continue
                tr_text = active_mt.translate(zh_text)

                if tr_text and tr_text.strip():
                    try:
                        from groundear.plugins.cleaner import clean_llm_translation, deduplicate_repetitions
                        tr_text = clean_llm_translation(tr_text)
                        tr_text = deduplicate_repetitions(tr_text)
                    except Exception:
                        pass
                    if not tr_text or not tr_text.strip():
                        continue
                    logger.info(f"[Altyazı ({self.target_lang.upper()})]: {tr_text}")
                    self.overlay.update_bilingual(zh_text, tr_text)
            except Exception as e:
                logger.error(f"[MT Worker Error]: {e}", exc_info=True)
            finally:
                self.mt_queue.task_done()

    def start(self):
        if self.is_running:
            return
        if not self.models_loaded:
            if self._model_loading:
                return
            self._model_loading = True
            self.model_load_error = None
            if hasattr(self.overlay, "update_status"):
                self.overlay.update_status("⏳ Seçili modeller yükleniyor...", "#f39c12")
            threading.Thread(
                target=self._load_models_and_start,
                name="ModelLoaderThread",
                daemon=True,
            ).start()
            return
        self._start_runtime()

    def _load_models_and_start(self):
        """Model seçimi tamamlandıktan sonra ses hattını başlatır."""
        if self._async_load_models():
            self._start_runtime()

    def _start_runtime(self):
        if self.is_running:
            return
        self.is_running = True
        threading.Thread(target=self.stt_worker, name="STTWorkerThread", daemon=True).start()
        threading.Thread(target=self.mt_worker, name="MTWorkerThread", daemon=True).start()
        self.audio_backend.start(self.audio_callback)
        logger.info("[Pipeline] GroundEar Canlı Altyazı Motoru Aktif!")

    def stop(self):
        self.is_running = False
        self.audio_backend.stop()
        if hasattr(self, "vad") and self.vad is not None:
            flushed = self.vad.flush()
            if flushed is not None and len(flushed) >= int(self.vad.sample_rate * 0.20):
                try:
                    self.stt_queue.put_nowait(flushed)
                except Exception:
                    pass
        if hasattr(self, "assembler") and self.assembler is not None:
            leftover = self.assembler.flush()
            if leftover is not None and len(leftover) > 0:
                try:
                    self.stt_queue.put_nowait(leftover)
                except Exception:
                    pass
        if hasattr(self.overlay, "update_status") and not self._model_loading:
            self.overlay.update_status(t("status_stopped"), "#8E8E93")
        logger.info("[Pipeline] GroundEar Motoru Durduruldu.")

    def toggle(self, active: bool):
        if active:
            self.start()
        else:
            self.stop()


def check_single_instance() -> Any:
    """Windows ve Linux üzerinde tek kopya (Single Instance) kilidi sağlar."""
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            # Evrensel GroundEar Mutex
            MUTEX_NAME = "GroundEar_SingleInstance_Mutex_v2"
            kernel32 = ctypes.windll.kernel32
            mutex = kernel32.CreateMutexW(None, False, MUTEX_NAME)
            last_error = kernel32.GetLastError()
            ERROR_ALREADY_EXISTS = 183
            if last_error == ERROR_ALREADY_EXISTS:
                return None  # Zaten açık!
            return mutex
        except Exception:
            return True
    return True


def main():
    if not HAS_GUI:
        print("\n" + "="*70)
        print(" [BİLGİLENDİRME] PySide6 bu Python ortamında kurulu değil!")
        print(" GUI modunu çalıştırmak için: pip install groundear[gui]")
        print("="*70 + "\n")
        sys.exit(1)

    # 1. Tek Kopya Kilidi Kontrolü (Single Instance Guard)
    instance_mutex = check_single_instance()
    if instance_mutex is None:
        logger.warning("[SingleInstance] GroundEar zaten çalışıyor! Yeni kopya başlatılmadı.")
        try:
            import ctypes
            user32 = ctypes.windll.user32
            hwnd = user32.FindWindowW(None, t("control_panel_title")) or user32.FindWindowW(None, "GroundEar - Kontrol Masası") or user32.FindWindowW(None, "GroundEar - Control Panel")
            if hwnd:
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                user32.SetForegroundWindow(hwnd)
            else:
                user32.MessageBoxW(0, t("single_instance_msg"), "GroundEar", 0x40)
        except Exception:
            pass
        sys.exit(0)

    logger.info("=== GroundEar Canlı Altyazı ve Çeviri Uygulaması Başlatılıyor ===")
    config = load_config()

    app = QApplication(sys.argv)
    
    # Teşhis raporu varsayılan olarak kapalıdır; yalnızca kullanıcı açarsa yazılır.
    if config.get("privacy", {}).get("collect_diagnostics", False):
        threading.Thread(target=collect_system_diagnostics, name="DiagnosticsThread", daemon=True).start()
    
    # Uygulama genelinde simge tanımla
    try:
        from PySide6.QtGui import QIcon
        base_dir = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        app_icon_path = os.path.join(base_dir, "app_icon.ico")
        if os.path.exists(app_icon_path):
            app.setWindowIcon(QIcon(app_icon_path))
    except Exception:
        pass
        
    # --- İLK KURULUM SİHİRBAZI ---
    try:
        from PySide6.QtCore import QSettings
        settings = QSettings("GroundEar", "GroundEar")
        skip_wizard = settings.value("skip_setup_wizard", False, type=bool)
        if not skip_wizard:
            from groundear.ui.setup_wizard import SetupWizardDialog
            wizard = SetupWizardDialog(config=config)
            needs_setup = not wizard.check_system()
            if needs_setup:
                wizard.exec()
    except Exception as e:
        logger.warning(f"Kurulum Sihirbazı açılamadı: {e}")

    overlay = SubtitleOverlay(config=config)
    panel = ControlPanel(overlay=overlay, config=config)

    # 2. Arayüzü ANINDA 1. saniyede ekranda göster (Kullanıcı hiç beklemez)
    # Şeffaf altyazı başlangıçta gizli tutulur; kullanıcı [Altyazı Penceresi] veya [Başlat] ile açar
    try:
        from PySide6.QtCore import QSettings
        ov_settings = QSettings("GroundEar", "Overlay")
        if ov_settings.value("show_on_startup", False, type=bool):
            overlay.show()
        else:
            overlay.hide()
    except Exception:
        overlay.hide()

    panel.show()
    panel.activateWindow()
    panel.raise_()
    app.processEvents()
    logger.info("Arayüz ekranda görüntülendi.")

    # 3. Ses aygıtlarını listele (10ms senkron, sıfır çakışma)
    if hasattr(AudioCapture, "get_output_devices"):
        try:
            logger.info("Ses aygıtları taranıyor...")
            devices = AudioCapture.get_output_devices()
            panel.populate_devices(devices)
            logger.info(f"Ses aygıtları hazır: {len(devices)} aktif aygıt listelendi.")
        except Exception as e:
            logger.warning(f"Ses aygıtları listelenirken hata: {e}")

    # 4. Boru hattını başlat (Modeller arka planda asenkron yüklenir)
    logger.info("Boru hattı oluşturuluyor...")
    pipeline = ApplicationPipeline(config=config, overlay=overlay, control_panel=panel)

    panel.on_toggle_pipeline.connect(pipeline.toggle)
    panel.on_device_changed.connect(pipeline.switch_audio_device)
    panel.on_vad_profile_changed.connect(pipeline.switch_vad_profile)
    panel.on_music_mode_toggled.connect(pipeline.toggle_music_mode)
    panel.on_vocal_eq_toggled.connect(pipeline.toggle_vocal_eq)
    panel.on_text_stitch_toggled.connect(pipeline.toggle_text_stitch)
    panel.on_beam_search_toggled.connect(pipeline.toggle_beam_search)
    panel.on_language_changed.connect(pipeline.switch_languages)
    panel.on_stt_changed.connect(pipeline.switch_stt_engine)
    panel.on_engine_changed.connect(pipeline.switch_translation_engine)

    # Başlangıçta kayıtlı müzik, vokal EQ, metin dikişi ve beam search tercihlerini boru hattına senkronize et
    if hasattr(panel, "chk_music_mode") and panel.chk_music_mode.isChecked():
        pipeline.toggle_music_mode(True)
    if hasattr(panel, "chk_vocal_eq") and panel.chk_vocal_eq.isChecked():
        pipeline.toggle_vocal_eq(True)
    if hasattr(panel, "chk_text_stitch") and panel.chk_text_stitch.isChecked():
        pipeline.toggle_text_stitch(True)
    if hasattr(panel, "chk_beam_search") and panel.chk_beam_search.isChecked():
        pipeline.toggle_beam_search(True)

    logger.info("Sistem hazır. Modelleri yüklemek ve çeviriyi başlatmak için arayüzdeki 'CANLI ÇEVİRİYİ BAŞLAT' düğmesine tıklayın.")

    try:
        ret = app.exec()
        pipeline.stop()
        sys.exit(ret)
    except KeyboardInterrupt:
        pipeline.stop()
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Ana döngü hatası: {e}", exc_info=True)
        pipeline.stop()
        sys.exit(1)


if __name__ == "__main__":
    main()
