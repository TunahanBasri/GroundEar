"""
GroundEar :: STT Sürücüleri
"""
from groundear.drivers.stt.base_stt import BaseSTT
from groundear.drivers.stt.sensevoice_engine import SenseVoiceSTT

try:
    from groundear.drivers.stt.paraformer_engine import ParaformerSTT
except ImportError:
    ParaformerSTT = None

try:
    from groundear.drivers.stt.whisper_engine import WhisperSTT, WhisperTurboSTT
except ImportError:
    WhisperSTT = None
    WhisperTurboSTT = None

try:
    from groundear.drivers.stt.qwen3_asr_engine import Qwen3ASR
except ImportError:
    Qwen3ASR = None

__all__ = [
    "BaseSTT",
    "SenseVoiceSTT",
    "ParaformerSTT",
    "WhisperSTT",
    "WhisperTurboSTT",
    "Qwen3ASR",
]

