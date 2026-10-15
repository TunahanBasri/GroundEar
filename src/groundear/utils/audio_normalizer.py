"""
Ses Dizisi Tepe Normalizasyon Yardımcısı.
teknikanaliz.md Kural 4 (DRY Standartı): whisper, paraformer ve sensevoice için ortak normalizasyon.
"""
import numpy as np

def normalize_audio_peak(audio_data: np.ndarray, threshold: float = 0.05, max_target: float = 0.95) -> np.ndarray:
    """
    16kHz ses verisini gürültü tabanını koruyarak tepe değerine göre normalize eder.
    Bozuk sürücülerden gelebilecek NaN ve Sonsuz (Inf) değerleri otomatik temizler.
    """
    if len(audio_data) == 0:
        return audio_data

    if not np.isfinite(audio_data).all():
        audio_data = np.nan_to_num(audio_data, copy=True, nan=0.0, posinf=0.0, neginf=0.0)

    peak = float(np.max(np.abs(audio_data)))
    if peak > threshold:
        return audio_data / max(peak, max_target)
    return audio_data

def clean_audio_buffer(audio_data: np.ndarray) -> np.ndarray:
    """Tamponu NaN/Inf temizleyerek normalize eder."""
    return normalize_audio_peak(audio_data)

