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

try:
    from groundear.drivers.stt.firered_engine import FireRedASRSTT
except ImportError:
    FireRedASRSTT = None

try:
    from groundear.drivers.stt.parakeet_engine import ParakeetTDTSTT, ParakeetSTT
except ImportError:
    ParakeetTDTSTT = None
    ParakeetSTT = None

__all__ = [
    "BaseSTT",
    "SenseVoiceSTT",
    "ParaformerSTT",
    "FireRedASRSTT",
    "ParakeetTDTSTT",
    "ParakeetSTT",
    "WhisperSTT",
    "WhisperTurboSTT",
    "Qwen3ASR",
]

