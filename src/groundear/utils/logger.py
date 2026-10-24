"""
GroundEar :: Çoklu Platform (Windows & Linux) Diagnostik ve Hata Loglama Sistemi.
İzole loglama, donanım/sürücü durum tespiti ve evrensel çökme (crash) yakalayıcı.
"""
import os
import sys
import platform
import logging
import traceback
import threading
import json
from datetime import datetime

# Log dizini repo kökü / logs
try:
    if getattr(sys, "frozen", False):
        BASE_DIR = os.path.dirname(sys.executable)
    else:
        BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    LOG_DIR = os.path.join(BASE_DIR, "logs")
    os.makedirs(LOG_DIR, exist_ok=True)
except Exception:
    # Program Files gibi salt-okunur konumlarda LocalAppData'ya düş
    app_data = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
    LOG_DIR = os.path.join(app_data, "GroundEar", "logs")
    os.makedirs(LOG_DIR, exist_ok=True)

MAIN_LOG_PATH = os.path.join(LOG_DIR, "groundear.log")
CRASH_LOG_PATH = os.path.join(LOG_DIR, "crash.log")
DIAG_LOG_PATH = os.path.join(LOG_DIR, "system_diagnostics.json")

# 1. Standart Python Logging Yapılandırması
logger = logging.getLogger("groundear")
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    from logging.handlers import RotatingFileHandler
    # Dönen Dosya Handler (Maks 5 MB, 3 Yedek)
    file_handler = RotatingFileHandler(
        MAIN_LOG_PATH, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(threadName)s] [%(filename)s:%(lineno)d] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_fmt)
    logger.addHandler(file_handler)

    # Konsol Handler (Varsa Renkli/Temiz Bilgilendirme)
    if sys.stdout is not None:
        try:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            console_fmt = logging.Formatter("[%(levelname)s] %(message)s")
            console_handler.setFormatter(console_fmt)
            logger.addHandler(console_handler)
        except Exception:
            pass

    # Root logger'a da bağla ki alt modüllerin logları da groundear.log'a aksın
    try:
        root_log = logging.getLogger()
        if not any(isinstance(h, RotatingFileHandler) for h in root_log.handlers):
            root_log.addHandler(file_handler)
    except Exception:
        pass

def get_logger():
    return logger

# 2. Donanım, Sürücü ve İşletim Sistemi Teşhis Raporu Toplayıcı
def collect_system_diagnostics() -> dict:
    diag = {
        "timestamp": datetime.now().isoformat(),
        "platform": {
            "os": platform.system(),
            "os_release": platform.release(),
            "os_version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "python_executable": sys.executable,
        },
        "display_server": os.environ.get("XDG_SESSION_TYPE", "windows" if sys.platform == "win32" else "unknown"),
        "hardware": {},
        "audio_subsystem": {},
        "models": {},
        "packages": {}
    }

    # CPU Bilgileri
    diag["hardware"]["cpu_count_logical"] = os.cpu_count()
    try:
        if sys.platform == "linux":
            with open("/proc/cpuinfo", "r") as f:
                for line in f:
                    if "model name" in line:
                        diag["hardware"]["cpu_model"] = line.split(":", 1)[1].strip()
                        break
        elif sys.platform == "win32":
            diag["hardware"]["cpu_model"] = platform.processor()
    except Exception as e:
        diag["hardware"]["cpu_model_err"] = str(e)

    # GPU & CUDA Bilgileri
    try:
        import ctranslate2
        diag["hardware"]["ctranslate2_version"] = ctranslate2.__version__
        diag["hardware"]["cuda_device_count"] = ctranslate2.get_cuda_device_count()
        diag["hardware"]["cuda_supported_types"] = list(ctranslate2.get_supported_compute_types("cuda"))
        diag["hardware"]["cpu_supported_types"] = list(ctranslate2.get_supported_compute_types("cpu"))
    except Exception as e:
        diag["hardware"]["ctranslate2_error"] = str(e)

    try:
        import torch
        diag["hardware"]["torch_version"] = torch.__version__
        diag["hardware"]["torch_cuda_available"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            diag["hardware"]["gpu_name"] = torch.cuda.get_device_name(0)
    except Exception as e:
        diag["hardware"]["torch_error"] = str(e)

    # Ses Sürücüsü Bilgileri
    if sys.platform == "win32":
        try:
            import pyaudiowpatch as pyaudio
            p = pyaudio.PyAudio()
            devices = []
            for i in range(p.get_device_count()):
                info = p.get_device_info_by_index(i)
                if info.get("isLoopbackDevice", False):
                    devices.append(info.get("name"))
            diag["audio_subsystem"]["windows_loopback_devices"] = devices
            p.terminate()
        except Exception as e:
            diag["audio_subsystem"]["wasapi_error"] = str(e)
    else:
        try:
            import soundcard as sc
            mics = sc.all_microphones(include_loopback=True)
            diag["audio_subsystem"]["linux_pipewire_monitors"] = [m.name for m in mics]
        except Exception as e:
            diag["audio_subsystem"]["pipewire_error"] = str(e)

    # Model Dosya Varlığı
    models_dir = os.path.join(BASE_DIR, "models")
    model_paths = {
        "sensevoice_onnx": os.path.join(models_dir, "sensevoice", "model.int8.onnx"),
        "sensevoice_tokens": os.path.join(models_dir, "sensevoice", "tokens.txt"),
        "nllb_ct2_3.3b": os.path.join(models_dir, "nllb_ct2_3.3b", "model.bin"),
        "nllb_ct2_1.3b": os.path.join(models_dir, "nllb_ct2_1.3b", "model.bin"),
    }
    for k, p in model_paths.items():
        diag["models"][k] = {
            "exists": os.path.exists(p),
            "size_mb": round(os.path.getsize(p) / (1024*1024), 2) if os.path.exists(p) else 0
        }

    # Kritik Paket Sürümleri (VRAM dostu temel bağımlılıklar)
    for pkg_name in ["sherpa_onnx", "transformers", "PySide6", "ctranslate2"]:
        try:
            mod = __import__(pkg_name)
            diag["packages"][pkg_name] = getattr(mod, "__version__", "installed")
        except Exception as e:
            diag["packages"][pkg_name] = f"NOT INSTALLED: {e}"

    # JSON Olarak Kaydet
    try:
        with open(DIAG_LOG_PATH, "w", encoding="utf-8") as f:
            json.dump(diag, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

    return diag

# 3. Evrensel Çökme (Crash) Yakalayıcı
def handle_uncaught_exception(exc_type, exc_value, exc_traceback, thread_name=None):
    """Ana thread veya worker thread'lerde yakalanmayan hataları anında crash.log'a döker."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    thread_info = thread_name or threading.current_thread().name
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    crash_report = []
    crash_report.append("=" * 70)
    crash_report.append(f"  [KRİTİK ÇÖKME RAPORU / CRASH DUMP] - {now_str}")
    crash_report.append(f"  İş Parçacığı (Thread) : {thread_info}")
    crash_report.append(f"  İşletim Sistemi       : {platform.system()} ({platform.release()})")
    crash_report.append("=" * 70)
    crash_report.append("\nHata Detayı:")
    crash_report.extend(traceback.format_exception(exc_type, exc_value, exc_traceback))
    crash_report.append("\n" + "=" * 70 + "\n")

    crash_text = "\n".join(crash_report)

    # 1. crash.log dosyasına yaz
    try:
        with open(CRASH_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(crash_text)
    except Exception:
        pass

    # 2. Ana log dosyasına logla
    logger.critical(f"UNCAUGHT EXCEPTION in {thread_info}:\n{crash_text}")

    # 3. Ekrana kırmızı/belirgin hata bildirimi bas
    print("\n" + "!" * 70, file=sys.stderr)
    print(f"[GroundEar ÇÖKME OLUŞTU!] Detaylı rapor kaydedildi:", file=sys.stderr)
    print(f"  -> Log Dosyası: {CRASH_LOG_PATH}", file=sys.stderr)
    print("!" * 70, file=sys.stderr)
    print(crash_text, file=sys.stderr)

# Global Hook Kurulumu
def install_crash_handlers():
    sys.excepthook = handle_uncaught_exception

    def threading_excepthook(args):
        handle_uncaught_exception(
            args.exc_type,
            args.exc_value,
            args.exc_traceback,
            thread_name=args.thread.name if args.thread else None
        )
    threading.excepthook = threading_excepthook
    logger.info(f"[Diagnostics] Evrensel hata yakalayıcı ve log motoru devrede. Log: {MAIN_LOG_PATH}")

install_crash_handlers()
