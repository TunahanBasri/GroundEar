"""
GroundEar :: src/drivers/segment/auto_detect.py
Profil seçici — kullanıcı preset'ini uygun segmentasyon sürücüsüne bağlar.

Önemli Mimari Not:
  Auto-detect METIN üzerinde çalışır (STT sonrası semantik faz).
  Akustik faz (VAD) için doğrudan preset kullanılır.
  "Ses gelmeden önce dil bilinemez" gerçeğine saygı duyulur.
"""

from __future__ import annotations
from typing import Dict, Type
from groundear.core.interfaces import BaseSegmenter
from groundear.drivers.segment.cjk_segment    import CJKSegmenter
from groundear.drivers.segment.latin_segment  import LatinSegmenter
from groundear.drivers.segment.arabic_segment import ArabicSegmenter

# ── Preset → Segmenter Haritası ───────────────────────────────────────────────
# Kullanıcı config.yaml'da "segmentation.preset: donghua" yazar, bu harita seçer.
PRESET_MAP: Dict[str, Type[BaseSegmenter]] = {
    # CJK profilleri
    "donghua":  CJKSegmenter,
    "anime":    CJKSegmenter,
    "chinese":  CJKSegmenter,
    "japanese": CJKSegmenter,
    "korean":   CJKSegmenter,
    "cjk":      CJKSegmenter,
    # Latin profilleri
    "movie":    LatinSegmenter,
    "general":  LatinSegmenter,
    "english":  LatinSegmenter,
    "latin":    LatinSegmenter,
    "video":    LatinSegmenter,
    # Arapça profilleri
    "arabic":   ArabicSegmenter,
    "farsi":    ArabicSegmenter,
    "urdu":     ArabicSegmenter,
}

_DEFAULT_PRESET = "donghua"  # Proje kökeni: Xianxia/Donghua


def get_segmenter(preset: str = "auto") -> BaseSegmenter:
    """
    Preset adını alır, uygun sürücü örneğini döndürür.

    preset = "auto" → STT ilk metnine göre tespit yapılır (detect_from_text).
    preset = <bilinen ad> → Doğrudan ilgili sürücü döndürülür.
    preset = <bilinmeyen> → Uyarı verip varsayılan (donghua) kullanılır.
    """
    key = preset.lower().strip()

    if key == "auto":
        # "auto" modda başlangıç sürücüsü: CJK (en sık kullanılan profil)
        # İlk STT metninden sonra detect_from_text() çağrılarak değiştirilebilir.
        return CJKSegmenter()

    cls = PRESET_MAP.get(key)
    if cls is None:
        import logging
        logging.getLogger("groundear.segment").warning(
            "Bilinmeyen segmentasyon preset'i: '%s'. Varsayılan '%s' kullanılıyor.",
            preset, _DEFAULT_PRESET
        )
        cls = PRESET_MAP[_DEFAULT_PRESET]

    return cls()


def detect_from_text(text: str) -> BaseSegmenter:
    """
    Semantik faz: STT metnine bakarak sürücü tahmin eder.
    CJK unicode aralığı → CJKSegmenter
    Arapça unicode aralığı → ArabicSegmenter
    Diğer → LatinSegmenter
    """
    if not text:
        return CJKSegmenter()

    # Karakter tabanlı tahmin — sıfır bağımlılık, 0.01ms
    cjk_count    = sum(1 for c in text if "\u4E00" <= c <= "\u9FFF"
                                        or "\u3040" <= c <= "\u30FF"  # Hiragana/Katakana
                                        or "\uAC00" <= c <= "\uD7A3") # Hangul
    arabic_count = sum(1 for c in text if "\u0600" <= c <= "\u06FF"
                                        or "\u0750" <= c <= "\u077F")
    total = len(text)

    if total == 0:
        return LatinSegmenter()

    if cjk_count / total > 0.3:
        return CJKSegmenter()
    if arabic_count / total > 0.3:
        return ArabicSegmenter()
    return LatinSegmenter()
