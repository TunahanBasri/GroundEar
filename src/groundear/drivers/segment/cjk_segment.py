"""
GroundEar :: src/drivers/segment/cjk_segment.py
Çince / Japonca / Korece segmentasyon sürücüsü.

Akustik Faz : VAD sessizlik toleransı 850ms (CJK konuşma ritmi)
Semantik Faz: Cümle sonu noktalama → 。！？!?  + 40 karakter sınırı
"""

from __future__ import annotations
import re
from groundear.core.interfaces import BaseSegmenter

# CJK cümle sonu noktalama kümesi
_CJK_BOUNDARIES = re.compile(r"[。！？!?…]+")


class CJKSegmenter(BaseSegmenter):
    """
    Donghua / Anime / Çince video profili.
    Kullanım: preset: donghua / preset: anime
    """

    @property
    def vad_silence_ms(self) -> int:
        return 850  # CJK daha yavaş ritim, uzun VAD toleransı

    @property
    def max_chars(self) -> int:
        return 40   # Zorla kırma sınırı

    def is_sentence_boundary(self, text: str) -> bool:
        """Noktalama işareti VE/VEYA 40 karakter aşımı."""
        if _CJK_BOUNDARIES.search(text):
            return True
        if len(text) >= self.max_chars:
            return True
        return False
