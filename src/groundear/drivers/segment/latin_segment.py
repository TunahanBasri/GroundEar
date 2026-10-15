"""
GroundEar :: src/drivers/segment/latin_segment.py
Latin alfabesi segmentasyon sürücüsü.

Akustik Faz : VAD sessizlik toleransı 500ms (Latin dil ritmi daha hızlı)
Semantik Faz: . ! ? sonu + 80 karakter sınırı
"""

from __future__ import annotations
import re
from groundear.core.interfaces import BaseSegmenter

_LATIN_BOUNDARIES = re.compile(r"[.!?]+(?:\s|$)")


class LatinSegmenter(BaseSegmenter):
    """
    Genel Film / Dizi / Video İngilizce-Türkçe profili.
    Kullanım: preset: movie / preset: general
    """

    @property
    def vad_silence_ms(self) -> int:
        return 500  # Latin dillerde konuşma daha hızlı

    @property
    def max_chars(self) -> int:
        return 80   # Latin cümleler CJK'ya göre daha uzun

    def is_sentence_boundary(self, text: str) -> bool:
        if _LATIN_BOUNDARIES.search(text):
            return True
        if len(text) >= self.max_chars:
            return True
        return False
