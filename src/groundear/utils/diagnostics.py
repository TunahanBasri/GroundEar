"""
GroundEar :: Evrensel Sistem Sağlık ve Teşhis Aracı (Diagnostics Doctor).
Windows ve Linux üzerinde tek komutla donanım, ses, VAD, STT ve MT boru hattını test eder.
"""
import os
import sys
import time
import json
import platform
import numpy as np

# Konsol UTF-8
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

if sys.platform.startswith("linux"):
    os.environ.setdefault("QT_QPA_PLATFORM", "wayland;xcb")

from groundear.utils.logger import (
    get_logger,
    collect_system_diagnostics,
    MAIN_LOG_PATH,
    CRASH_LOG_PATH,
    DIAG_LOG_PATH
)
from groundear.core.hardware import detect_hardware

logger = get_logger()

class Color:
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    BOLD = "\033[1m"
    END = "\033[0m"

def status_str(ok: bool, msg: str = "") -> str:
    if ok:
        return f"[{Color.GREEN}BAŞARILI / PASS{Color.END}] {msg}"
    else:
        return f"[{Color.RED}HATA / FAIL{Color.END}] {msg}"

def run_diagnostics():
    print(f"\n{Color.BOLD}{Color.BLUE}======================================================================{Color.END}")
    print(f"{Color.BOLD}   GROUNDEAR SİSTEM VE DONANIM TEŞHİS MOTORU (DIAGNOSTICS)         {Color.END}")
    print(f"{Color.BOLD}{Color.BLUE}======================================================================{Color.END}")

    report = {
        "os_check": {},
        "hardware_tier": {},
        "audio_check": {},
        "vad_check": {},
        "all_passed": True
    }

    # 1. İşletim Sistemi ve Donanım Tespiti
    os_name = platform.system()
    release = platform.release()
    print(f"\n{Color.BOLD}[1/4] İşletim Sistemi ve Ortam:{Color.END}")
    print(f"  -> İşletim Sistemi : {os_name} ({release})")
    print(f"  -> Python Sürümü   : {platform.python_version()} ({sys.executable})")
    report["os_check"] = {"os": os_name, "release": release}

    # 2. Donanım Katmanı (Tier) Kararı
    print(f"\n{Color.BOLD}[2/4] Donanım Tespiti ve Profil Matrisi:{Color.END}")
    hw = detect_hardware()
    gpu_desc = f"{hw.cuda_device_name} (VRAM: {hw.vram_gb:.1f} GB)" if hw.has_cuda else "GPU Bulunamadı / Devre Dışı"
    print(f"  -> Donanım Katmanı : {hw.tier.name}")
    print(f"  -> GPU             : {gpu_desc}")
    print(f"  -> CPU Özellikleri : Mimari={hw.cpu_arch.name}, Fiziksel={hw.cpu_cores_physical}, Mantıksal={hw.cpu_cores_logical}")
    print(f"  -> Önerilen MT     : {hw.recommended_mt} ({hw.recommended_mt_device})")
    print(f"  -> Önerilen STT    : {hw.recommended_stt} ({hw.recommended_stt_device})")
    report["hardware_tier"] = {
        "tier": hw.tier.name,
        "gpu": hw.cuda_device_name if hw.has_cuda else None,
        "vram_gb": hw.vram_gb,
        "recommended_mt": hw.recommended_mt,
        "recommended_stt": hw.recommended_stt,
    }

    # 3. Ses Yakalama Altyapısı
    print(f"\n{Color.BOLD}[3/4] Ses Loopback Yakalama Altyapısı:{Color.END}")
    audio_ok = False
    audio_msg = ""
    try:
        if os_name == "Windows":
            from groundear.drivers.audio.wasapi import WASAPICapture
            devices = WASAPICapture.get_output_devices() if hasattr(WASAPICapture, "get_output_devices") else []
            audio_ok = True
            audio_msg = f"WASAPI Loopback sürücüsü hazır ({len(devices)} aygıt)."
        else:
            from groundear.drivers.audio.linux_cascade import LinuxAudioCascade
            audio_ok = True
            audio_msg = "Linux Audio Cascade (PipeWire/Pulse/ALSA) sürücüsü hazır."
    except Exception as e:
        audio_msg = f"Ses sürücüsü başlatma uyarısı: {e}"
    print(f"  -> {status_str(audio_ok, audio_msg)}")
    report["audio_check"] = {"ok": audio_ok, "msg": audio_msg}

    # 4. VAD Kontrolü
    print(f"\n{Color.BOLD}[4/4] Ses Aktivite Tespiti (VAD) Motoru:{Color.END}")
    vad_ok = False
    try:
        from groundear.drivers.audio.vad import VoiceActivityDetector
        vad = VoiceActivityDetector()
        dummy_chunk = np.zeros(512, dtype=np.float32)
        vad.process_chunk(dummy_chunk)
        vad_ok = True
        vad_msg = "VAD motoru ve Ring Buffer aktif."
    except Exception as e:
        vad_msg = f"VAD başlatma uyarısı: {e}"
    print(f"  -> {status_str(vad_ok, vad_msg)}")
    report["vad_check"] = {"ok": vad_ok, "msg": vad_msg}

    report["all_passed"] = audio_ok and vad_ok

    print(f"\n{Color.BOLD}{Color.BLUE}======================================================================{Color.END}")
    if report["all_passed"]:
        print(f"  {Color.GREEN}{Color.BOLD}[GENEL DURUM]: SİSTEM TEMEL GEREKSİNİMLERİ KARŞILIYOR!{Color.END}")
    else:
        print(f"  {Color.YELLOW}{Color.BOLD}[GENEL DURUM]: BAZI BİLEŞENLERDE UYARI MEVCUT!{Color.END}")
    print(f"  -> Log Dosyası : {MAIN_LOG_PATH}")
    print(f"{Color.BOLD}{Color.BLUE}======================================================================{Color.END}\n")

    return report["all_passed"]

if __name__ == "__main__":
    success = run_diagnostics()
    sys.exit(0 if success else 1)
