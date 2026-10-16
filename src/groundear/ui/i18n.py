"""
GroundEar :: Çok Dilli Arayüz Yerelleştirme Modülü (i18n)
=============================================================================
Harici paket bağımlılığı olmadan, hafif ve performanslı arayüz yerelleştirmesi sunar.
Arayüz dili (UI Language), altyazı hedef dilinden (Translation Target Language)
tamamen bağımsız çalışır.
"""

from typing import Dict, Any

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "tr": {
        # Genel & Header
        "app_title": "GroundEar",
        "tagline": "Yerin kulağı var. Artık ekranınızın da var.",
        "status_ready": "●  Hazır",
        "status_listening": "●  Ses Dinleniyor",
        "status_translating": "●  Çevriliyor",
        "status_paused": "●  Duraklatıldı",
        "status_error": "●  Hata",

        # Sekmeler
        "tab_basic": "Temel",
        "tab_models": "Modeller",
        "tab_view": "Görünüm",
        "tab_adv": "Gelişmiş",

        # Temel Sekmesi
        "section_audio": "SES GİRİŞİ (LOOPBACK / HOPARLÖR)",
        "sub_audio": "Oyun veya video sesini yakalayan doğrudan donanım mikseri.",
        "default_audio_source": "Varsayılan Sistem Sesi (Loopback)",
        "section_lang": "DİL ÇİFTİ",
        "sub_lang": "Konuşulan kaynak dil ve çevrilecek hedef altyazı dili.",
        "section_control": "DURUM & KONTROL",
        "btn_start": "CANLI ÇEVİRİYİ BAŞLAT",
        "btn_stop": "CANLI ÇEVİRİYİ DURDUR",
        "btn_overlay": "Altyazı Penceresi",
        "btn_save_subs": "💾 Altyazıları Kaydet",
        "no_models_warning": "Çeviriye başlamak için en az bir STT ve MT modeli kurulu olmalıdır. 'Modeller' sekmesinden tek tıkla model ekleyebilirsiniz.",

        # Modeller Sekmesi
        "section_stt": "SES TANIMA (STT) MOTORU",
        "sub_stt": "Konuşma sesini metne dönüştürür. CPU'da 0 MB VRAM ile çalışır.",
        "section_mt": "ÇEVİRİ (MT) MOTORU",
        "sub_mt": "Kaynak metni hedef dile çeviren yapay zeka modeli.",
        "btn_add_model": "Model Ekle",

        # Görünüm Sekmesi
        "section_view": "ALTYAZI TİPOGRAFİSİ VE OPAKLIĞI",
        "font_size": "Yazı Boyutu",
        "bg_opacity": "Arka Plan Opaklığı",
        "font_family": "Yazı Tipi Ailesi",

        # Gelişmiş Sekmesi
        "section_ui_lang": "ARAYÜZ DİLİ (UI LANGUAGE)",
        "sub_ui_lang": "Kontrol masası ve butonların görüntülenme dili.",
        "section_hotkeys": "GLOBAL KLAVYE KISAYOLLARI",
        "chk_hotkeys": "Global Kısayolları Etkinleştir",
        "hk_overlay_toggle": "Altyazı Penceresini Göster / Gizle",
        "hk_pipeline_toggle": "Canlı Çeviriyi Başlat / Duraklat",
        "hk_lock_toggle": "Tıklama Geçirgenliği Kilidi (Film & Oyun Modu)",
        "section_tools": "SİSTEM ARAÇLARI",
        "btn_check_update": "Güncellemeleri Denetle",
        "btn_export_history": "Altyazı Geçmişini Dışa Aktar",
        "btn_reset_defaults": "Varsayılan Ayarlara Sıfırla",

        # Sihirbaz / Onboarding
        "wizard_title": "GroundEar - Hoş Geldiniz",
        "wizard_ready_header": "🚀 GroundEar Çalışmaya Hazır!",
        "wizard_desc": (
            "Sistem motoru ve kütüphaneler başarıyla hazırlandı. Çeviri yapabilmek için "
            "cihazınızda henüz bir ses tanıma (STT) veya çeviri modeli (MT) bulunmuyor.\n\n"
            "Dilerseniz önerilen modelleri şimdi tek tıkla indirebilir veya doğrudan uygulamayı "
            "başlatıp arayüzü ve ayarları keşfedebilirsiniz."
        ),
        "wizard_btn_download": "📥 Modelleri Şimdi İndir",
        "wizard_btn_explore": "🚀 Uygulamayı Başlat (Arayüzü Keşfet)",
        "wizard_status_deps_ok": "✅ Sistem Motoru & Kütüphaneler: Hazır",
        "wizard_status_deps_missing": "⚠️ Eksik Paketler: {pkgs}",
        "wizard_status_no_models": "ℹ️ AI Modelleri: Henüz indirilmedi (Arayüzden sonradan eklenebilir)",
        "wizard_status_models_ok": "✅ AI Modelleri: Kurulu ve Hazır",
        "wizard_dont_show_again": "Bu karşılama ekranını başlangıçta bir daha gösterme",

        # Model Hub
        "hub_title": "📦 Model Hub — Tek Tıkla Model İndir & Bağla",
        "hub_subtitle": "İndirilen tüm modeller anında Kontrol Masası açılır menüsüne eklenir.",
        "hub_tab_presets": "⭐ Önerilenler",
        "hub_tab_hf": "🌐 Hugging Face",
        "hub_tab_ollama": "🦙 Ollama",
        "hub_section_stt": "🎙️ Ses Tanıma Motorları (STT — Konuşmayı Metne Döker)",
        "hub_section_stt_desc": "0 MB GPU VRAM tüketir, CPU üzerinde ultra düşük gecikmeyle çalışır.",
        "hub_section_mt": "🧠 Çeviri Motorları (MT — Metni Hedef Dile Çevirir)",
        "hub_section_mt_desc": "Metinleri doğrudan Türkçeye veya hedef dile çeviren sinir ağı modelleri.",
        "hub_custom_hf_desc": "Hugging Face üzerindeki herhangi bir CTranslate2 veya ONNX modelini doğrudan indirin:",
        "hub_custom_hf_btn": "📥 Modeli İndir ve Sisteme Ekle",
        "hub_ollama_desc": "Bilgisayarınızdaki yerel Ollama servisine yeni bir model çekin:",
        "hub_ollama_btn": "🦙 Ollama Modeli Çek (Pull)",
        "btn_download": "📥 İndir",
        "btn_installed": "✅ Kurulu",
        "btn_cancel_dl": "⏹ İndirmeyi İptal Et",
    },
    "en": {
        # General & Header
        "app_title": "GroundEar",
        "tagline": "The ground has ears. Now your screen does too.",
        "status_ready": "●  Ready",
        "status_listening": "●  Audio Listening",
        "status_translating": "●  Translating",
        "status_paused": "●  Paused",
        "status_error": "●  Error",

        # Tabs
        "tab_basic": "General",
        "tab_models": "Models",
        "tab_view": "Appearance",
        "tab_adv": "Advanced",

        # Basic Tab
        "section_audio": "AUDIO INPUT (LOOPBACK / SPEAKER)",
        "sub_audio": "Direct hardware sound mixer capturing game or video audio.",
        "default_audio_source": "Default System Audio (Loopback)",
        "section_lang": "LANGUAGE PAIR",
        "sub_lang": "Spoken source language and target subtitle translation language.",
        "section_control": "STATUS & CONTROL",
        "btn_start": "START LIVE TRANSLATION",
        "btn_stop": "STOP LIVE TRANSLATION",
        "btn_overlay": "Subtitle Overlay",
        "btn_save_subs": "💾 Save Subtitles",
        "no_models_warning": "At least one STT and MT model must be installed to start translating. You can add models anytime from the 'Models' tab.",

        # Models Tab
        "section_stt": "SPEECH-TO-TEXT (STT) ENGINE",
        "sub_stt": "Transcribes spoken audio into text. Runs on CPU with 0 MB VRAM impact.",
        "section_mt": "MACHINE TRANSLATION (MT) ENGINE",
        "sub_mt": "Neural model translating source transcript into target subtitles.",
        "btn_add_model": "Add Model",

        # Appearance Tab
        "section_view": "SUBTITLE TYPOGRAPHY & OPACITY",
        "font_size": "Font Size",
        "bg_opacity": "Background Opacity",
        "font_family": "Font Family",

        # Advanced Tab
        "section_ui_lang": "INTERFACE LANGUAGE (UI LANGUAGE)",
        "sub_ui_lang": "Display language for buttons, menus, and control panel.",
        "section_hotkeys": "GLOBAL KEYBOARD SHORTCUTS",
        "chk_hotkeys": "Enable Global Shortcuts",
        "hk_overlay_toggle": "Show / Hide Subtitle Overlay",
        "hk_pipeline_toggle": "Start / Pause Live Translation",
        "hk_lock_toggle": "Click-Through Transparency Lock (Game Mode)",
        "section_tools": "SYSTEM TOOLS",
        "btn_check_update": "Check for Updates",
        "btn_export_history": "Export Subtitle History",
        "btn_reset_defaults": "Reset to Default Settings",

        # Setup Wizard / Onboarding
        "wizard_title": "GroundEar - Welcome",
        "wizard_ready_header": "🚀 GroundEar is Ready!",
        "wizard_desc": (
            "System engine and runtime libraries are ready. Currently, no speech recognition (STT) "
            "or machine translation (MT) models are installed on your device.\n\n"
            "You can download recommended models now, or launch the application immediately "
            "to explore the control panel and settings."
        ),
        "wizard_btn_download": "📥 Download Models Now",
        "wizard_btn_explore": "🚀 Launch App (Explore UI)",
        "wizard_status_deps_ok": "✅ System Engine & Libraries: Ready",
        "wizard_status_deps_missing": "⚠️ Missing Packages: {pkgs}",
        "wizard_status_no_models": "ℹ️ AI Models: Not yet installed (Can be added from UI later)",
        "wizard_status_models_ok": "✅ AI Models: Installed and Ready",
        "wizard_dont_show_again": "Don't show this welcome screen on startup again",

        # Model Hub
        "hub_title": "📦 Model Hub — One-Click Model Downloader",
        "hub_subtitle": "Downloaded models appear instantly in the Control Panel dropdown.",
        "hub_tab_presets": "⭐ Recommended",
        "hub_tab_hf": "🌐 Hugging Face",
        "hub_tab_ollama": "🦙 Ollama",
        "hub_section_stt": "🎙️ Speech Recognition (STT — Audio to Text)",
        "hub_section_stt_desc": "Zero GPU VRAM footprint, ultra low-latency on CPU.",
        "hub_section_mt": "🧠 Translation Engines (MT — Text to Target Language)",
        "hub_section_mt_desc": "Neural network models translating transcribed text into target language.",
        "hub_custom_hf_desc": "Download any CTranslate2 or ONNX model directly from Hugging Face:",
        "hub_custom_hf_btn": "📥 Download and Add Model to System",
        "hub_ollama_desc": "Pull a new model to your local Ollama service:",
        "hub_ollama_btn": "🦙 Pull Ollama Model",
        "btn_download": "📥 Download",
        "btn_installed": "✅ Installed",
        "btn_cancel_dl": "⏹ Cancel Download",
    }
}

SUPPORTED_UI_LANGUAGES = {
    "en": "🇬🇧 English",
    "tr": "🇹🇷 Türkçe",
}


def detect_system_language() -> str:
    """
    Sistem dilini evrensel olarak tespit eder:
    - Önceden QSettings'e kaydedilmiş bir dil varsa onu kullanır.
    - Yoksa işletim sistemi yerelini (locale / LANG) sorgular.
    - Türkçe ise 'tr', dünyanın geri kalanı için küresel standart 'en' döner.
    """
    try:
        from PySide6.QtCore import QSettings
        settings = QSettings("GroundEar", "Overlay")
        saved = settings.value("ui_language", None)
        if saved and str(saved) in TRANSLATIONS:
            return str(saved)
    except Exception:
        pass

    try:
        import locale, os
        loc = os.environ.get("LANG", "") or os.environ.get("LC_ALL", "")
        if not loc:
            try:
                loc = locale.getlocale()[0] or ""
            except Exception:
                loc = ""
        if not loc:
            try:
                loc = getattr(locale, "getdefaultlocale", lambda: ("", ""))()[0] or ""
            except Exception:
                loc = ""
        if loc and loc.lower().startswith("tr"):
            return "tr"
    except Exception:
        pass

    return "en"


_current_lang = detect_system_language()


def set_ui_language(lang_code: str) -> None:
    """Aktif arayüz dilini ayarlar ('tr' veya 'en')."""
    global _current_lang
    if lang_code in TRANSLATIONS:
        _current_lang = lang_code
        try:
            from PySide6.QtCore import QSettings
            settings = QSettings("GroundEar", "Overlay")
            settings.setValue("ui_language", lang_code)
        except Exception:
            pass


def get_ui_language() -> str:
    """Mevcut arayüz dili kodunu döndürür ('tr' veya 'en')."""
    return _current_lang


def t(key: str, default: str = "", **kwargs) -> str:
    """Belirtilen anahtarın mevcut dildeki karşılığını döndürür (opsiyonel format parametreleri destekli)."""
    lang_dict = TRANSLATIONS.get(_current_lang, TRANSLATIONS["en"])
    text = lang_dict.get(key, TRANSLATIONS["en"].get(key, default or key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            pass
    return text
