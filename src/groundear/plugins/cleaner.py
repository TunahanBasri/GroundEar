"""
Altyazı Çıktı Temizleyici ve Meta-Gürültü Filtresi.
LLM veya NMT modellerinden dönebilecek sohbet kalıntılarını, etiketleri ve parantezleri eler.
"""
import re

def clean_llm_translation(raw_text: str, source_text: str = "") -> str:
    if not raw_text or not raw_text.strip():
        return ""

    text = raw_text.strip()

    # Meta-chatter ve LLM sistem hata/red ifadelerini ele
    meta_reject_phrases = [
        "Lütfen çevirmek istediğiniz",
        "Üzgünüm, ama bu metni",
        "Üzgünüm, yapay zeka olarak",
        "I am sorry, but",
        "As an AI, I cannot",
        "Açıklama:",
        "Explanation:",
        "Doğru cevap:",
        "Translation:",
        "Here is the translation:",
        "Sure, here is",
        "Sure, here's",
    ]
    for phrase in meta_reject_phrases:
        if text.lower().startswith(phrase.lower()):
            return ""

    # Satırlara böl ve ilk anlamlı çeviriyi al
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    cleaned_line = ""

    prefixes = [
        "Türkçe Çeviri:", "Turkçe Çeviri:", "Türkçe:", "Turkce:",
        "Turkish Translation:", "Turkish:", "Altyazı:", "Altyazısı:",
        "Çeviri:", "Ceviri:"
    ]

    for line in lines:
        for prefix in prefixes:
            if prefix.lower() in line.lower():
                # Prefix sonrasını al
                idx = line.lower().find(prefix.lower())
                line = line[idx + len(prefix):].strip()

        # Konuşmacı ve diyalog etiketlerini temizle (Örn: "Öğrenci: ...", "Speaker 1: ...")
        line = re.sub(r'^(?:Öğrenci|Öğretmen|Karakter|Çocuk|Kadın|Adam|Speaker \d+|Konuşmacı \d+|Çince|Türkçe|İngilizce|Translation|Subtitle):\s*', '', line, flags=re.IGNORECASE).strip()

        # Tırnak işaretlerini ve diyalog tirelerini temizle
        line = line.strip('"' + "'" + '“' + '”' + '«' + '»' + '`' + ':')
        if line.startswith("- "):
            line = line[2:].strip()
        elif line.startswith("-"):
            line = line[1:].strip()

        if line and len(line) >= 1:
            cleaned_line = line
            break

    # Eğer sadece Çeviri/Altyazı gibi başlık kaldıysa boş döndür
    if cleaned_line.lower() in ["çeviri", "ceviri", "altyazı", "altyazi", "translation", "subtitles"]:
        return ""

    # NLLB / MADLAD tekil mırıldanma ("嗯", "哦") halüsinasyonunu ele: Kaynakta 'bilmiyorum' yoksa 'Bilmiyorum' yazma
    norm_candidate = cleaned_line.lower().strip(" .!?-")
    if norm_candidate == "bilmiyorum":
        if source_text and not any(kw in source_text for kw in ["不知", "不懂", "明白", "清楚"]):
            return ""
    elif norm_candidate in ["aman tanrım", "aman tanrım - ne"]:
        if source_text and not any(kw in source_text for kw in ["天", "神", "天哪", "老天", "我的天"]):
            return ""
    elif any(rel_term in norm_candidate for rel_term in ["kur'an", "kuran", "kuran-ı kerim", "ayet", "sure ", "incil", "tevrat"]):
        if source_text and not any(kw in source_text for kw in ["古兰", "经", "圣经", "真主", "安拉", "穆斯林"]):
            return ""

    # Ardışık tekrar eden kelimeleri/halüsinasyonları temizle (Örn: Prens, Prens, Prens...)
    cleaned_line = deduplicate_repetitions(cleaned_line)

    # Gereksiz boşlukları toparla
    cleaned_line = re.sub(r'\s+', ' ', cleaned_line).strip()
    return cleaned_line


def deduplicate_repetitions(text: str) -> str:
    """
    Müzik veya sessizlikte modellerin ürettiği sonsuz tekrarları ve halüsinasyon döngülerini eler.
    Anlamsız hece/harf döngülerini ('WHAWHAWHA', 'S.T.A.P.R.I.S.H.O.K...', 'aaaaaa') doğrudan temizler.
    Ardışık kelime ve cümle tekrarlarını ('Merhaba! Merhaba!', 'Ben gidiyorum. Ben gidiyorum...') tek kopyaya indirir.
    """
    if not text:
        return ""
    text = text.strip()

    # 1. Anlamsız karakter/hece döngüleri ve gürültü kalıpları -> doğrudan boş string
    # a) 5 veya daha fazla aynı karakter: 'aaaaaa'
    if re.search(r'(.)\1{4,}', text):
        return ""
    # b) Noktalı tekil harf dizileri (örn: 'S.T.A.P.R.I.S.H.O.K')
    if re.search(r'(?:[A-Za-z]\.){3,}', text):
        return ""
    # c) Anlamsız hece döngüleri (örn: 'WHAWHAWHA')
    if re.search(r'\b([A-Za-z]{2,4})\1{2,}\b', text, flags=re.IGNORECASE):
        return ""

    # 2. Cümle, ibare ve kelime tekrarlarını tekilleştirme
    text = re.sub(r'\.{2,}', '.', text)
    for _ in range(3):
        # virgüllü veya noktalı çok kelimeli tekrarlar
        text = re.sub(r'(\b[^\n,!?.]+(?:[!?.]+|\b))(?:\s*,?\s*\1)+', r'\1', text, flags=re.IGNORECASE)
        # tek kelimelik tekrarlar (virgüllü veya boşluklu)
        text = re.sub(r'\b(\w+[!?.,;]?)(?:[,\s]+\1)+', r'\1', text, flags=re.IGNORECASE)

    return text.strip()



# %100 Çevrimdışı / Yerel Anime Terim Sözlüğü
# NLLB ve MT modellerinin motamot çevirdiği fantastik terimleri Türkçeleştirir
ANIME_GLOSSARY_TR = {
    r"\bkovboy\b": "çoban çocuk",
    r"\bKovboy\b": "Çoban Çocuk",
    r"\binek bırakan\b": "çoban çocuk",
    r"\bİnek bırakan\b": "Çoban çocuk",
    r"\bsığır güden\b": "çoban çocuk",
    r"\bPrens Ling Yuxi\b": "Prens Ling Yuxia",
    r"\bRuhun Prensi\b": "Prens Ling Yuxia",
    r"\bPrens Ling Yue\b": "Prens Ling Yuxia",
    r"\bŞeytan Ormanı\b": "İblis Tarikatı",
    r"\bİblis Ormanı\b": "İblis Tarikatı",
    r"\bKutsal Kitap Tanrı\b": "Kutsal Göksel Tarikat",
    r"\bYüce Tanrı burada\b": "Göklerin Kralı Wei burada",
}

# Modüler Glossary Engine Entegrasyonu
import os
from pathlib import Path
from typing import Optional
from groundear.plugins.glossary_engine import GlossaryEngine

_GLOSSARY_DIR = Path(__file__).resolve().parent / "glossaries"
_ACTIVE_GLOSSARY_ENGINE: Optional[GlossaryEngine] = None


def get_active_glossary(plugin_name: str = "donghua_xianxia.json") -> GlossaryEngine:
    """Modüler sözlük motorunu yükler ve döndürür."""
    global _ACTIVE_GLOSSARY_ENGINE
    if _ACTIVE_GLOSSARY_ENGINE is None:
        engine = GlossaryEngine()
        target = _GLOSSARY_DIR / plugin_name
        if target.exists():
            engine.load(target)
        _ACTIVE_GLOSSARY_ENGINE = engine
    return _ACTIVE_GLOSSARY_ENGINE


def set_active_glossary_plugin(plugin_name: str) -> bool:
    """Çalışma zamanında aktif sözlük eklentisini değiştirir (örn: 'general.json' veya 'donghua_xianxia.json')."""
    global _ACTIVE_GLOSSARY_ENGINE
    p = Path(plugin_name)
    if p.exists():
        _ACTIVE_GLOSSARY_ENGINE = GlossaryEngine().load(p)
        return True
    target = _GLOSSARY_DIR / plugin_name
    if target.exists():
        _ACTIVE_GLOSSARY_ENGINE = GlossaryEngine().load(target)
        return True
    return False


def apply_anime_glossary(text: str) -> str:
    """Yerel çevirideki motamot kelimeleri modüler sözlük motoruna göre düzeltir."""
    if not text:
        return ""
    try:
        engine = get_active_glossary()
        return engine.apply(text)
    except Exception:
        # Fallback to in-memory regex
        res = text
        for pattern, replacement in ANIME_GLOSSARY_TR.items():
            res = re.sub(pattern, replacement, res, flags=re.IGNORECASE)
        return res

