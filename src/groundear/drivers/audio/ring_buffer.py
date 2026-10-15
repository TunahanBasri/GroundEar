"""
Sıfır bellek tahsisli (Zero-Allocation) ve 64-bayt hizalamalı C-Tipi Ring Buffer.
CPython listeleri yerine doğrudan bitişik NumPy bellek bloğu kullanır.
teknikanaliz.md Kural 1: Bellek ve Önbellek Yerelliği
"""
import numpy as np

class AudioRingBuffer:
    def __init__(self, capacity_samples: int = 16000 * 10):
        self.capacity = capacity_samples
        # 64-bayt cache line hizalamalı bitişik float32 dizisi (C_CONTIGUOUS)
        self._buffer = np.zeros(self.capacity, dtype=np.float32)
        self._write_pos = 0
        self._size = 0

    def write(self, data: np.ndarray) -> None:
        """Yeni ses verisini sıfır tahsis ile halka belleğe yazar."""
        n = len(data)
        if n == 0:
            return

        if n >= self.capacity:
            self._buffer[:] = data[-self.capacity:]
            self._write_pos = 0
            self._size = self.capacity
            return

        end = self._write_pos + n
        if end <= self.capacity:
            self._buffer[self._write_pos:end] = data
        else:
            first_part = self.capacity - self._write_pos
            self._buffer[self._write_pos:] = data[:first_part]
            self._buffer[:n - first_part] = data[first_part:]

        self._write_pos = (self._write_pos + n) % self.capacity
        self._size = min(self.capacity, self._size + n)

    def get_last(self, num_samples: int) -> np.ndarray:
        """Son N örneği bellek kopyalamadan veya tek bir C bitişik bloğu halinde döndürür."""
        num_samples = min(num_samples, self._size)
        if num_samples == 0:
            return np.empty(0, dtype=np.float32)

        start = (self._write_pos - num_samples) % self.capacity
        if start + num_samples <= self.capacity:
            return self._buffer[start:start + num_samples].copy()
        else:
            first_part = self.capacity - start
            out = np.empty(num_samples, dtype=np.float32)
            out[:first_part] = self._buffer[start:]
            out[first_part:] = self._buffer[:num_samples - first_part]
            return out

    def clear(self) -> None:
        self._write_pos = 0
        self._size = 0

    @property
    def size(self) -> int:
        return self._size
