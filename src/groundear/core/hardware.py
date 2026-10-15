"""
GroundEar :: src/core/hardware.py
CachyOS felsefesi: Donanımı tespit et, ona göre motor seç.
Sıfır ağır bağımlılık — torch/cuda opsiyonel, stdlib yeterli.
"""

from __future__ import annotations

import platform
import subprocess
import sys
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional


# ── Tier Enum ────────────────────────────────────────────────────────────────

class HardwareTier(Enum):
    """Motor seçim kademeleri (CachyOS x86-64-v1/v2/v3/v4 mantığı)."""
    FULL_GPU    = auto()   # VRAM >= 3.5 GB  → Whisper(GPU) + NLLB(GPU)
    HYBRID      = auto()   # VRAM 1.5–3.5 GB → Whisper(GPU) + NLLB(CPU)
    FULL_CPU_V3 = auto()   # GPU yok, x86-64-v3 (AVX-512) → Faster-Whisper INT8 AVX512
    FULL_CPU_V2 = auto()   # GPU yok, x86-64-v2 (AVX2)    → FunASR ONNX (MKL)
    FULL_CPU_V1 = auto()   # GPU yok, sadece SSE4.2         → SenseVoice Lite
    APPLE_SILICON = auto() # M1/M2/M3 → CoreML backend


class CPUArch(Enum):
    X86_64_V4    = auto()  # AVX-512 + AVX-512VNNI
    X86_64_V3    = auto()  # AVX-512 (CachyOS tier 3)
    X86_64_V2    = auto()  # AVX2 + SSE4.2
    X86_64_V1    = auto()  # Sadece SSE4.2
    AARCH64      = auto()  # ARM64 (Apple M, Raspberry Pi 4+)
    UNKNOWN      = auto()


# ── Sonuç Dataclass ──────────────────────────────────────────────────────────

@dataclass
class HardwareProfile:
    os_name: str               = "unknown"    # "Windows" | "Linux" | "Darwin"
    cpu_arch: CPUArch          = CPUArch.UNKNOWN
    cpu_name: str              = "unknown"
    cpu_cores_physical: int    = 1
    cpu_cores_logical: int     = 1
    ram_gb: float              = 0.0
    has_cuda: bool             = False
    cuda_device_name: str      = ""
    vram_gb: float             = 0.0
    compute_capability: tuple  = (0, 0)
    tier: HardwareTier         = HardwareTier.FULL_CPU_V1
    # Önerilen motorlar (detector tarafından doldurulur)
    recommended_stt: str       = "sensevoice"
    recommended_mt: str        = "nllb_cpu"
    recommended_stt_device: str = "cpu"
    recommended_mt_device: str  = "cpu"
    warnings: list             = field(default_factory=list)


# ── Dedektör ────────────────────────────────────────────────────────────────

class HardwareDetector:
    """
    Sistem başlangıcında bir kez çalışır; sonuç önbelleğe alınır.
    Tasarım ilkesi: Bağımlılıklar başarısız olursa graceful fallback.
    """

    _cached: Optional[HardwareProfile] = None

    @classmethod
    def detect(cls, force: bool = False) -> HardwareProfile:
        if cls._cached and not force:
            return cls._cached
        p = HardwareProfile()
        cls._detect_os(p)
        cls._detect_cpu(p)
        cls._detect_ram(p)
        cls._detect_cuda(p)
        cls._decide_tier(p)
        cls._assign_engines(p)
        cls._cached = p
        return p

    # ── OS ──────────────────────────────────────────────────────────────────

    @staticmethod
    def _detect_os(p: HardwareProfile) -> None:
        p.os_name = platform.system()  # "Windows" | "Linux" | "Darwin"

    # ── CPU ─────────────────────────────────────────────────────────────────

    @staticmethod
    def _detect_cpu(p: HardwareProfile) -> None:
        import os
        p.cpu_name = platform.processor() or platform.machine()
        try:
            import psutil
            p.cpu_cores_physical = psutil.cpu_count(logical=False) or 1
            p.cpu_cores_logical  = psutil.cpu_count(logical=True)  or 1
        except ImportError:
            p.cpu_cores_logical = os.cpu_count() or 1

        machine = platform.machine().lower()
        if machine in ("arm64", "aarch64"):
            p.cpu_arch = CPUArch.AARCH64
            return

        # x86-64 tier tespiti — cpuinfo önce, fallback /proc/cpuinfo
        flags = HardwareDetector._get_cpu_flags()
        if {"avx512f", "avx512vnni"}.issubset(flags):
            p.cpu_arch = CPUArch.X86_64_V4
        elif "avx512f" in flags:
            p.cpu_arch = CPUArch.X86_64_V3
        elif "avx2" in flags:
            p.cpu_arch = CPUArch.X86_64_V2
        elif "sse4_2" in flags or "sse4.2" in flags:
            p.cpu_arch = CPUArch.X86_64_V1
        else:
            p.cpu_arch = CPUArch.UNKNOWN

    @staticmethod
    def _get_cpu_flags() -> set:
        """CPU flag setini döndür. Çok platform uyumlu."""
        flags: set = set()
        # Windows: wmic veya cpuinfo
        if platform.system() == "Windows":
            try:
                import cpuinfo  # py-cpuinfo (opsiyonel)
                info = cpuinfo.get_cpu_info()
                flags = {f.lower() for f in info.get("flags", [])}
            except ImportError:
                pass  # py-cpuinfo yoksa flag tespiti yapılamaz, UNKNOWN kalır
        # Linux: /proc/cpuinfo
        elif platform.system() == "Linux":
            try:
                with open("/proc/cpuinfo", "r") as f:
                    for line in f:
                        if line.startswith("flags"):
                            flags = set(line.split(":")[1].lower().split())
                            break
            except Exception:
                pass
        # macOS
        elif platform.system() == "Darwin":
            try:
                result = subprocess.run(
                    ["sysctl", "-n", "machdep.cpu.features"],
                    capture_output=True, text=True, timeout=2
                )
                flags = {f.lower() for f in result.stdout.split()}
            except Exception:
                pass
        return flags

    # ── RAM ─────────────────────────────────────────────────────────────────

    @staticmethod
    def _detect_ram(p: HardwareProfile) -> None:
        try:
            import psutil
            p.ram_gb = round(psutil.virtual_memory().total / (1024**3), 1)
        except ImportError:
            p.ram_gb = 0.0

    # ── CUDA ────────────────────────────────────────────────────────────────

    @staticmethod
    def _detect_cuda(p: HardwareProfile) -> None:
        try:
            import torch
            if not torch.cuda.is_available():
                return
            p.has_cuda = True
            p.cuda_device_name = torch.cuda.get_device_name(0)
            vram_bytes = torch.cuda.get_device_properties(0).total_memory
            p.vram_gb  = round(vram_bytes / (1024**3), 2)
            cc = torch.cuda.get_device_capability(0)
            p.compute_capability = (cc[0], cc[1])
        except ImportError:
            p.warnings.append("torch bulunamadı — CUDA tespiti atlandı.")
        except Exception as e:
            p.warnings.append(f"CUDA tespiti başarısız: {e}")

    # ── Tier Kararı ─────────────────────────────────────────────────────────

    @staticmethod
    def _decide_tier(p: HardwareProfile) -> None:
        # Apple Silicon → CoreML
        if p.cpu_arch == CPUArch.AARCH64 and p.os_name == "Darwin":
            p.tier = HardwareTier.APPLE_SILICON
            return

        # CUDA karar matrisi
        if p.has_cuda:
            if p.vram_gb >= 3.5:
                p.tier = HardwareTier.FULL_GPU
            elif p.vram_gb >= 1.5:
                p.tier = HardwareTier.HYBRID
            else:
                # CUDA var ama VRAM çok küçük → GPU kullanma, CPU'ya düş
                p.warnings.append(
                    f"CUDA tespit edildi ama VRAM çok düşük ({p.vram_gb:.1f} GB). "
                    "CPU moduna geçiliyor."
                )
                p.has_cuda = False  # downstream motorlar GPU kullanmasın

        # CPU tier (CUDA yoksa veya çok küçük VRAM)
        if not p.has_cuda:
            if p.cpu_arch in (CPUArch.X86_64_V4, CPUArch.X86_64_V3):
                p.tier = HardwareTier.FULL_CPU_V3
            elif p.cpu_arch == CPUArch.X86_64_V2:
                p.tier = HardwareTier.FULL_CPU_V2
            else:
                p.tier = HardwareTier.FULL_CPU_V1

    # ── Motor Ataması ────────────────────────────────────────────────────────

    @staticmethod
    def _assign_engines(p: HardwareProfile) -> None:
        """
        VRAM karar matrisi:
        ┌──────────────────┬──────────────────┬────────────────┐
        │ Tier             │ STT              │ MT             │
        ├──────────────────┼──────────────────┼────────────────┤
        │ FULL_GPU         │ whisper (cuda)   │ nllb (cuda)    │
        │ HYBRID           │ whisper (cuda)   │ nllb (cpu)     │
        │ FULL_CPU_V3      │ whisper INT8 AVX │ nllb (cpu)     │
        │ FULL_CPU_V2      │ sensevoice (mkl) │ nllb (cpu)     │
        │ FULL_CPU_V1      │ sensevoice lite  │ nllb (cpu)     │
        │ APPLE_SILICON    │ whisper (coreml) │ nllb (cpu)     │
        └──────────────────┴──────────────────┴────────────────┘
        """
        t = p.tier
        if t == HardwareTier.FULL_GPU:
            p.recommended_stt        = "whisper"
            p.recommended_stt_device = "cuda"
            p.recommended_mt         = "nllb"
            p.recommended_mt_device  = "cuda"
        elif t == HardwareTier.HYBRID:
            p.recommended_stt        = "whisper"
            p.recommended_stt_device = "cuda"
            p.recommended_mt         = "nllb"
            p.recommended_mt_device  = "cpu"
        elif t == HardwareTier.FULL_CPU_V3:
            p.recommended_stt        = "whisper"
            p.recommended_stt_device = "cpu"
            p.recommended_mt         = "nllb"
            p.recommended_mt_device  = "cpu"
        elif t == HardwareTier.FULL_CPU_V2:
            p.recommended_stt        = "sensevoice"
            p.recommended_stt_device = "cpu"
            p.recommended_mt         = "nllb"
            p.recommended_mt_device  = "cpu"
        elif t == HardwareTier.APPLE_SILICON:
            p.recommended_stt        = "whisper"
            p.recommended_stt_device = "mps"
            p.recommended_mt         = "nllb"
            p.recommended_mt_device  = "cpu"
        else:  # V1 / UNKNOWN
            p.recommended_stt        = "sensevoice"
            p.recommended_stt_device = "cpu"
            p.recommended_mt         = "nllb"
            p.recommended_mt_device  = "cpu"


# ── Yardımcı: Güzel Yazdır ──────────────────────────────────────────────────

def print_profile(p: HardwareProfile) -> None:
    tier_labels = {
        HardwareTier.FULL_GPU:      "🚀 Tam GPU Modu",
        HardwareTier.HYBRID:        "⚡ Hibrit Mod (STT GPU, MT CPU)",
        HardwareTier.FULL_CPU_V3:   "🔷 Tam CPU — AVX-512 (x86-64-v3)",
        HardwareTier.FULL_CPU_V2:   "🔹 Tam CPU — AVX2 (x86-64-v2)",
        HardwareTier.FULL_CPU_V1:   "⚪ Tam CPU — Temel (SSE4.2)",
        HardwareTier.APPLE_SILICON: "🍎 Apple Silicon (CoreML/MPS)",
    }
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("  GroundEar :: Donanım Tespiti")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"  OS         : {p.os_name}")
    print(f"  CPU        : {p.cpu_name}")
    print(f"  CPU Tier   : {p.cpu_arch.name}")
    print(f"  Çekirdek   : {p.cpu_cores_physical}P / {p.cpu_cores_logical}L")
    print(f"  RAM        : {p.ram_gb} GB")
    if p.has_cuda:
        print(f"  GPU        : {p.cuda_device_name}")
        print(f"  VRAM       : {p.vram_gb} GB  (CC {p.compute_capability[0]}.{p.compute_capability[1]})")
    else:
        print("  GPU        : (CUDA yok / kullanılmıyor)")
    print(f"\n  ► Tier     : {tier_labels.get(p.tier, p.tier.name)}")
    print(f"  ► STT      : {p.recommended_stt} @ {p.recommended_stt_device}")
    print(f"  ► MT       : {p.recommended_mt}  @ {p.recommended_mt_device}")
    if p.warnings:
        print("\n  ⚠️  Uyarılar:")
        for w in p.warnings:
            print(f"     • {w}")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")


def detect_hardware(force: bool = False) -> HardwareProfile:
    """Modül seviyesi kolay erişim fonksiyonu."""
    return HardwareDetector.detect(force=force)


# ── CLI: Doğrudan Çalıştırma ─────────────────────────────────────────────────

if __name__ == "__main__":
    profile = HardwareDetector.detect()
    print_profile(profile)
