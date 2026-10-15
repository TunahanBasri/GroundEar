"""
GroundEar :: Çok Dilli Dil Adaptörü ve Eşleme Motoru (LanguageAdapter)
=============================================================================
Kullanıcı arayüzündeki basit dil kodlarını (zh, en, tr, ja vb.):
- NLLB Flores-200 kodlarına (zho_Hans, eng_Latn, tur_Latn)
- MADLAD-400 hedef etiketlerine (<2tr>, <2en>)
- Whisper ISO kodlarına (zh, en, None for auto)
otomatik olarak dönüştürür.
"""

from typing import Dict, Any, Optional, List, Tuple

# Desteklenen Popüler Diller Kataloğu
SUPPORTED_LANGUAGES = [
    {"code": "zh", "name": "Çince (Mandarin)", "flag": "🇨🇳", "nllb": "zho_Hans", "whisper": "zh"},
    {"code": "en", "name": "İngilizce", "flag": "🇬🇧", "nllb": "eng_Latn", "whisper": "en"},
    {"code": "ja", "name": "Japonca", "flag": "🇯🇵", "nllb": "jpn_Jpan", "whisper": "ja"},
    {"code": "ko", "name": "Korece", "flag": "🇰🇷", "nllb": "kor_Hang", "whisper": "ko"},
    {"code": "de", "name": "Almanca", "flag": "🇩🇪", "nllb": "deu_Latn", "whisper": "de"},
    {"code": "fr", "name": "Fransızca", "flag": "🇫🇷", "nllb": "fra_Latn", "whisper": "fr"},
    {"code": "es", "name": "İspanyolca", "flag": "🇪🇸", "nllb": "spa_Latn", "whisper": "es"},
    {"code": "ru", "name": "Rusça", "flag": "🇷🇺", "nllb": "rus_Cyrl", "whisper": "ru"},
    {"code": "ar", "name": "Arapça", "flag": "🇸🇦", "nllb": "arb_Arab", "whisper": "ar"},
    {"code": "el", "name": "Yunanca", "flag": "🇬🇷", "nllb": "ell_Grek", "whisper": "el"},
    {"code": "tr", "name": "Türkçe", "flag": "🇹🇷", "nllb": "tur_Latn", "whisper": "tr"},
]

# Hızlı erişim lookup haritaları
_CODE_TO_LANG = {item["code"]: item for item in SUPPORTED_LANGUAGES}


def get_supported_source_languages() -> List[Tuple[str, str]]:
    """Kaynak dil seçim kutusu için (kod, etiket) listesi döner."""
    items = [("auto", "🌐 Otomatik Algıla (Auto-Detect)")]
    for item in SUPPORTED_LANGUAGES:
        items.append((item["code"], f"{item['flag']} {item['name']}"))
    return items


def get_supported_target_languages() -> List[Tuple[str, str]]:
    """Hedef dil seçim kutusu için (kod, etiket) listesi döner."""
    targets = ["tr", "en", "de", "fr", "es", "ru", "ar", "ja", "ko", "zh"]
    items = []
    for code in targets:
        if code in _CODE_TO_LANG:
            item = _CODE_TO_LANG[code]
            items.append((code, f"{item['flag']} {item['name']}"))
    return items


def get_language_display_tag(src_code: str, tgt_code: str) -> str:
    """Altyazı rozeti için şık etiket üretir (örn: '🇨🇳 ZH ➔ 🇹🇷 TR')."""
    src_info = _CODE_TO_LANG.get(src_code, {"flag": "🌐", "code": src_code.upper()})
    tgt_info = _CODE_TO_LANG.get(tgt_code, {"flag": "🇹🇷", "code": tgt_code.upper()})

    src_flag = "🌐" if src_code == "auto" else src_info.get("flag", "")
    src_text = "OTO" if src_code == "auto" else src_code.upper()
    tgt_flag = tgt_info.get("flag", "")
    tgt_text = tgt_code.upper()

    return f"{src_flag} {src_text} ➔ {tgt_flag} {tgt_text}"


def resolve_nllb_code(lang_code: str, fallback: str = "tur_Latn") -> str:
    """Basit dil kodunu (zh, en) Meta NLLB-200 Flores etiketine çevirir."""
    if lang_code in _CODE_TO_LANG:
        return _CODE_TO_LANG[lang_code]["nllb"]
    return fallback


def resolve_madlad_prefix(tgt_code: str) -> str:
    """Hedef dil kodunu Google MADLAD-400 önekine çevirir (örn: '<2tr>')."""
    return f"<2{tgt_code}>"


def resolve_whisper_code(src_code: str) -> Optional[str]:
    """Kaynak dil kodunu Whisper dil koduna çevirir (auto için None döner)."""
    if src_code == "auto":
        return None
    if src_code in _CODE_TO_LANG:
        return _CODE_TO_LANG[src_code]["whisper"]
    return src_code


def get_language_flag(lang_code: str) -> str:
    """Dil koduna ait bayrak emojisini döner."""
    if lang_code == "auto":
        return "🌐"
    if lang_code in _CODE_TO_LANG:
        return _CODE_TO_LANG[lang_code].get("flag", "🌐")
    return "🌐"


def get_language_name(lang_code: str) -> str:
    """Dil koduna ait Türkçe adı döner (örn: 'İngilizce', 'Çince')."""
    if lang_code == "auto":
        return "Otomatik Algılanan Dil"
    if lang_code in _CODE_TO_LANG:
        return _CODE_TO_LANG[lang_code].get("name", lang_code)
    return lang_code
