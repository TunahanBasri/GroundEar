import abc
import numpy as np
from typing import Callable, Optional

class BaseAudioCapture(abc.ABC):
    """Abstract base class for system audio capture (loopback)."""

    def __init__(self, sample_rate: int = 16000, channels: int = 1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.is_running = False

    @abc.abstractmethod
    def start(self, callback: Callable[[np.ndarray], None]) -> None:
        """Start capturing audio stream asynchronously and pass chunks (float32, 16kHz mono) to callback."""
        pass

    @abc.abstractmethod
    def stop(self) -> None:
        """Stop capturing audio stream."""
        pass
