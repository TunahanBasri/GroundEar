import abc
import numpy as np
from typing import Dict, Any, Union
from groundear.core.interfaces import BaseSTTEngine


class BaseSTT(BaseSTTEngine):
    """Abstract Base Class for Speech-To-Text (STT) Engines."""

    def __init__(self, language: str = "zh", config: Dict[str, Any] = None):
        self.language = language
        self.config = config or {}

    @abc.abstractmethod
    def transcribe(self, audio_data: Union[np.ndarray, bytes], sample_rate: int = 16000) -> str:
        """
        Transcribe 16kHz float32 audio array into text.
        Returns transcribed string.
        """
        pass

    def unload(self) -> None:
        """GPU/CPU belleğini serbest bırakır (VRAM Hot-Swap Protokolü)."""
        pass
