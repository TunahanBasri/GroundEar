"""
Polyphase Sinc Resampler (48kHz -> 16kHz).
Nyquist frekansı üzerindeki seslerin 0-8kHz aralığına katlanmasını (aliasing) engeller.
teknikanaliz.md Kural 1 & 3: Sinyal Bütünlüğü ve Matematiksel Doğruluk
"""
import numpy as np
from math import gcd

try:
    from scipy.signal import resample_poly
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

class PolyphaseResampler:
    def __init__(self, in_rate: int = 48000, out_rate: int = 16000):
        self.in_rate = in_rate
        self.out_rate = out_rate
        
        g = gcd(in_rate, out_rate)
        self.up = out_rate // g
        self.down = in_rate // g
        self.is_integer_down = (self.up == 1 and self.down > 1)
        
        # Filtre katsayıları ve durum değişkenleri (Stateful)
        self.has_scipy = HAS_SCIPY
        self._zi = None
        self._phase = 0
        self._rem_audio = np.array([], dtype=np.float32)
        self._rem_t = 0.0
        
        if self.has_scipy and self.up != self.down:
            from scipy.signal import firwin, lfilter_zi
            cutoff = (min(in_rate, out_rate) * 0.45) / (in_rate * 0.5)
            # Kaiser pencereli bant sınırlayıcı alçak geçiren filtre (Anti-aliasing)
            num_taps = 61 if self.is_integer_down else 75
            self.b = firwin(num_taps, cutoff, window=('kaiser', 5.0)).astype(np.float32)
            self.a = np.array([1.0], dtype=np.float32)
            self._zi = lfilter_zi(self.b, self.a) * 0.0

    def reset(self):
        """Filtre durumunu ve tamponları sıfırlar."""
        if self._zi is not None:
            self._zi.fill(0.0)
        self._phase = 0
        self._rem_audio = np.array([], dtype=np.float32)
        self._rem_t = 0.0

    def process(self, audio: np.ndarray) -> np.ndarray:
        if len(audio) == 0 or self.up == self.down:
            return audio.astype(np.float32)

        if not isinstance(audio, np.ndarray):
            audio = np.asarray(audio, dtype=np.float32)

        if self.has_scipy and self._zi is not None:
            from scipy.signal import lfilter
            filt, self._zi = lfilter(self.b, self.a, audio, zi=self._zi)
            
            # 1. Durum: Tamsayı katsayılı decimation (Örn: 48kHz -> 16kHz, 32kHz -> 16kHz)
            if self.is_integer_down:
                down = self.down
                idx = np.arange(self._phase, len(filt), down)
                out = filt[idx]
                self._phase = (down - ((len(filt) - self._phase) % down)) % down
                return out.astype(np.float32)

            # 2. Durum: Rasyonel kesirli oran (Örn: 44.1kHz -> 16kHz)
            step = self.in_rate / self.out_rate
            buf = np.concatenate([self._rem_audio, filt]) if len(self._rem_audio) > 0 else filt
            
            t_indices = np.arange(self._rem_t, len(buf) - 1, step)
            if len(t_indices) > 0:
                idx_floor = t_indices.astype(int)
                frac = t_indices - idx_floor
                out = (1.0 - frac) * buf[idx_floor] + frac * buf[idx_floor + 1]
                last_t = t_indices[-1]
                self._rem_t = float((last_t + step) - int(last_t))
                self._rem_audio = buf[int(last_t):].copy()
                return out.astype(np.float32)
            else:
                self._rem_audio = buf.copy()
                return np.empty(0, dtype=np.float32)
        else:
            # Yedek decimation (SciPy yoksa)
            if self.down > 1 and self.up == 1:
                return audio[::self.down].astype(np.float32)
            num_samples = int(len(audio) * self.out_rate / self.in_rate)
            idx = np.linspace(0, len(audio) - 1, num_samples).astype(np.int32)
            return audio[idx].astype(np.float32)
