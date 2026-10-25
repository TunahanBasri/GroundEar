"""
GroundEar :: Akustik Vokal EQ Parlatma (0ms Gecikmeli Donanım DSP Filtresi).
Sub-basları (<140Hz) ve enstrüman çamurunu keser, 2.5kHz - 4.5kHz vokal varlığını parlatır.
"""
import numpy as np


class VocalEqualizer:
    """
    Sıfır gecikmeli (0 ms) parametrik vokal ekolayzırı.
    Şarkılarda davul tokmağı ve bas gitarları bastırıp şarkıcının sesini öne fırlatır.
    """

    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate
        self.sos_hp = None
        self.sos_boost = None
        self.zi_hp = None
        self.zi_boost = None

        try:
            from scipy.signal import butter
            # 140Hz 4. derece Highpass (Bas, kick davul ve titreşimleri yok eder)
            self.sos_hp = butter(4, 140, btype="highpass", fs=sample_rate, output="sos")
            # 2600Hz - 4200Hz Vokal Varlık (Presence) koridoru
            self.sos_boost = butter(2, [2600, 4200], btype="bandpass", fs=sample_rate, output="sos")
            self.zi_hp = np.zeros((self.sos_hp.shape[0], 2), dtype=np.float32)
            self.zi_boost = np.zeros((self.sos_boost.shape[0], 2), dtype=np.float32)
        except Exception as e:
            self.sos_hp = None
            self.sos_boost = None

    def reset(self):
        """Filtre iç durumlarını sıfırlar."""
        if self.sos_hp is not None:
            self.zi_hp = np.zeros((self.sos_hp.shape[0], 2), dtype=np.float32)
        if self.sos_boost is not None:
            self.zi_boost = np.zeros((self.sos_boost.shape[0], 2), dtype=np.float32)

    def process(self, audio: np.ndarray) -> np.ndarray:
        """
        Gelen ses parçasını filtreler.
        0ms ek gecikme ile çalışır.
        """
        if audio is None or len(audio) == 0 or self.sos_hp is None:
            return audio

        try:
            from scipy.signal import sosfilt
            # 1. Sub-bas kesimi
            filtered, self.zi_hp = sosfilt(self.sos_hp, audio, zi=self.zi_hp)
            # 2. Vokal bandını öne çıkarma (+3.5 dB)
            boosted, self.zi_boost = sosfilt(self.sos_boost, audio, zi=self.zi_boost)
            out = (filtered + 0.45 * boosted).astype(np.float32)
            if np.all(np.isfinite(out)):
                return out
        except Exception:
            pass
        return audio
