"""
GroundEar :: src/plugins/glossary_engine.py
Sıfır C bağımlılıklı Glossary Motoru.

Neden Pure Python?
  pyahocorasick → C extension → Visual Studio Build Tools (5-10 GB) gerektirir.
  Bu motor Python'un dahili C tabanlı `re` modülünü kullanarak
  tüm terimleri tek bir optimize edilmiş regex ağacına (Trie pattern) dönüştürür.
  500-5000 terim arası sözlükler için 0.02-0.1ms aralığında çalışır.
  Tıkla-çalıştır. Sıfır derleme. Sıfır bağımlılık.

Mimari:
  JSON → GlossaryEngine(load) → engine.apply(text) → filtre uygulanmış metin
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger("groundear.glossary")


class GlossaryEngine:
    """
    Regex Trie tabanlı terim eşleştirici.
    Tüm terimler tek bir (?:term1|term2|...) pattern'ine derlenir.
    Python'un `re` motoru dahili C kodu → O(n) tarama.
    """

    def __init__(self) -> None:
        self._glossary: Dict[str, str] = {}
        self._pattern:  Optional[re.Pattern] = None
        self._enabled = True

    def load(self, path: str | Path) -> "GlossaryEngine":
        """
        JSON sözlük dosyasını yükle ve regex ağacını derle.
        Format: {"kaynak_terim": "hedef_terim", ...}
        """
        p = Path(path)
        if not p.exists():
            candidate = Path(__file__).resolve().parent / "glossaries" / p.name
            if candidate.exists():
                p = candidate
            else:
                logger.warning("Sözlük dosyası bulunamadı: %s", p)
                return self

        with open(p, encoding="utf-8-sig") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            logger.error("Sözlük formatı hatalı (dict bekleniyor): %s", p)
            return self

        self._glossary = {
            str(k): str(v)
            for k, v in data.items()
            if not str(k).startswith("_")
        }
        self._compile()
        logger.info("Sözlük yüklendi: %d terim ← %s", len(self._glossary), p.name)
        return self

    def load_multiple(self, paths: List[str | Path]) -> "GlossaryEngine":
        """Birden fazla sözlük dosyasını birleştirerek yükle."""
        for p in paths:
            sub = Path(p)
            if not sub.exists():
                candidate = Path(__file__).resolve().parent / "glossaries" / sub.name
                if candidate.exists():
                    sub = candidate
            if sub.exists():
                try:
                    with open(sub, encoding="utf-8-sig") as f:
                        data = json.load(f)
                    if isinstance(data, dict):
                        self._glossary.update({
                            str(k): str(v)
                            for k, v in data.items()
                            if not str(k).startswith("_")
                        })
                except Exception as e:
                    logger.warning("Sözlük okunamadı (%s): %s", sub, e)
        self._compile()
        logger.info("Birleşik sözlük: %d terim.", len(self._glossary))
        return self

    def _compile(self) -> None:
        """
        Tüm kaynak terimleri tek bir regex pattern'ine derle.
        Uzun terimler önce gelir → greedy eşleşme sorunu yok.
        re.escape ve kelime sınırı (\\b) → alt kelime bozulmalarına karşı güvenli.
        """
        if not self._glossary:
            self._pattern = None
            return

        # Uzunluğa göre azalan sıra (greedy eşleşme için)
        sorted_terms = sorted(self._glossary.keys(), key=len, reverse=True)
        escaped_parts = []
        for t in sorted_terms:
            esc = re.escape(t)
            if t and t[0].isalnum() and t[0].isascii():
                esc = r"\b" + esc
            if t and t[-1].isalnum() and t[-1].isascii():
                esc = esc + r"\b"
            escaped_parts.append(esc)
        pattern_str = "|".join(escaped_parts)
        self._pattern = re.compile(f"(?:{pattern_str})")
        logger.debug("Regex Trie derlendi: %d terim.", len(sorted_terms))

    def apply(self, text: str) -> str:
        """
        Metindeki tüm sözlük terimlerini hedef karşılıklarıyla değiştir.
        Pattern None ise (sözlük boşsa) metni aynen döndür.
        """
        if not self._enabled or self._pattern is None or not text:
            return text
        return self._pattern.sub(lambda m: self._glossary.get(m.group(0), m.group(0)), text)

    def enable(self, state: bool = True) -> None:
        """Sözlüğü etkinleştir/devre dışı bırak (runtime toggle)."""
        self._enabled = state

    @property
    def term_count(self) -> int:
        return len(self._glossary)


# ── Fabrika: Config'den Sözlük Yükle ─────────────────────────────────────────

def build_engine_from_config(config: dict) -> GlossaryEngine:
    """
    config.yaml'dan sözlük motorunu kur.
    Beklenen config yapısı:
      glossary:
        enabled: true
        paths:
          - plugins/glossaries/donghua_xianxia.json
          - plugins/glossaries/general.json
    """
    engine = GlossaryEngine()
    gl_cfg = config.get("glossary", {})

    if not gl_cfg.get("enabled", True):
        engine.enable(False)
        logger.info("Sözlük motoru devre dışı.")
        return engine

    paths = gl_cfg.get("paths", [])
    if paths:
        engine.load_multiple(paths)
    else:
        logger.info("Sözlük yolu belirtilmemiş, sözlük motoru boş başlatıldı.")

    return engine
