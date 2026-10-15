"""
GroundEar :: src/drivers/segment/arabic_segment.py
Arapça / Farsça / Urduca segmentasyon sürücüsü (RTL).

Akustik Faz : VAD sessizlik toleransı 600ms
Semantik Faz: Arapça/Farsça noktalama (؟ ۔ !) + 60 karakter sınırı
"""

from __future__ import annotations
import re
from groundear.core.interfaces import BaseSegmenter

# Arapça ve Farsça noktalama
_ARABIC_BOUNDARIES = re.compile(r"[؟!.\u06D4\u061F]+")


class ArabicSegmenter(BaseSegmenter):
    """
    Arapça / Farsça / Urduca içerik profili (RTL dilleri).
    Kullanım: preset: arabic / preset: farsi
    """

    @property
    def vad_silence_ms(self) -> int:
        return 600

    @property
    def max_chars(self) -> int:
        return 60

    def is_sentence_boundary(self, text: str) -> bool:
        if _ARABIC_BOUNDARIES.search(text):
            return True
        if len(text) >= self.max_chars:
            return True
        return False
