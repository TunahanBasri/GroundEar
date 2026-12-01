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
        "lbl_vad_profile": "Ses Algılama Modu:",
        "vad_profile_music_anime": "🎵 Müzik, Anime ve Dizi (Doğal Akış)",
        "vad_profile_gaming": "⚡ Hızlı Diyalog ve Oyun (Düşük Gecikme)",
        "vad_desc_music_anime": "Cümlelerin ortadan bölünmesini önler; müzikli sahnelerde ve repliklerde doğal konuşma akışını korur.",
        "vad_desc_gaming": "Hızlı aksiyon ve rekabetçi oyun diyaloglarında altyazıyı anında ekrana düşürür.",
        "chk_music_mode": "🎵 Deneysel: Müzik / Şarkı Modu",
        "chk_music_mode_tooltip": "Şarkılar ve müzik videolarındaki sözleri yakalamak için VAD kilidini kaldırır ve akıllı 4s pencereleme uygular.",
        "chk_vocal_eq": "🎚️ Vokal EQ Parlatma (Bas Kesme & Netlik)",
        "chk_vocal_eq_tooltip": "Bateri ve bas enstrümanları kısıp şarkıcının sesini öne çıkarır (0ms gecikme).",
        "chk_text_stitch": "🧵 Akıllı Metin Dikişi (Hece & Kelime Birleştirici)",
        "chk_text_stitch_tooltip": "Örtüşen ses bloklarındaki ardışık kelimeleri birleştirir; altyazıda kelime tekrarını ve hece kopmalarını önler.",
        "chk_beam_search": "🎯 Parakeet Beam Search (Genişletilmiş Arama - 4 Yol)",
        "chk_beam_search_tooltip": "Modelin en güçlü 4 olası kelime yolunu yarıştırarak hızlı şarkı ve kafiyelerde doğruluk oranını artırır.",
        "section_lang": "DİL ÇİFTİ",
        "sub_lang": "Konuşulan kaynak dil ve çevrilecek hedef altyazı dili.",
        "section_control": "DURUM & KONTROL",
        "btn_start": "CANLI ÇEVİRİYİ BAŞLAT",
        "btn_stop": "CANLI ÇEVİRİYİ DURDUR",
        "btn_overlay": "Altyazı Penceresi",
        "btn_tour_guide": "💡 Rehber",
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
        "section_sub_active": "1. ALTYAZI (AKTİF ÇEVİRİ)",
        "section_sub_prev": "2. ALTYAZI (ÜSTE KAYAN / SMART ROLL)",
        "lbl_sub_color": "Yazı Rengi",
        "lbl_sub_opacity": "Yazı Opaklığı",
        "btn_custom_color": "Özel...",
        "chk_compact_overlay": "Sinematik Oyun Modu (Üst Durum Çubuğunu Gizle)",
        "font_size": "Yazı Boyutu",
        "bg_opacity": "Pencere Arka Plan Opaklığı",
        "font_family": "Yazı Tipi Ailesi",
        "chk_overlay_startup": "Açılışta Altyazı Penceresini Göster",
        "menu_open_panel": "⚙️ Kontrol Masasını Aç",
        "menu_toggle_compact": "🎮 Sinematik Oyun Modu",
        "menu_toggle_lock": "🔒 Tıklama Geçirgenliği (Oyun Kilidi) [Ctrl+Alt+L]",
        "menu_clear_sub": "🧹 Altyazıyı Temizle",
        "menu_hide_overlay": "✕ Altyazıyı Gizle",
        "btn_unlock_overlay": "🔓 Kilidi Aç (Ctrl+Alt+L)",
        "overlay_lock_banner_initial": "🔒 OYUN KİLİDİ AKTİF · KİLİDİ AÇMAK İÇİN: Ctrl + Alt + L",
        "overlay_lock_banner_settled": "🔒 Kilitli (Çıkış: Ctrl+Alt+L)",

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
        "btn_model_hub": "Model Hub",
        "btn_refresh": "🔄 Yenile",
        "hub_title": "📦 Model Hub — Tek Tıkla Model İndir & Bağla",
        "hub_title_stt": "🎙️ GroundEar — Ses Tanıma (STT) Model Yöneticisi",
        "hub_title_mt": "🧠 GroundEar — Çeviri (MT) Model Yöneticisi",
        "hub_subtitle": "İndirilen tüm modeller anında Kontrol Masası açılır menüsüne eklenir.",
        "hub_tab_presets": "⭐ Önerilenler",
        "hub_tab_hf": "🌐 Hugging Face",
        "hub_tab_ollama": "🦙 Ollama",
        "hub_tab_stt": "🎙️ Ses Tanıma (STT)",
        "hub_tab_mt": "🧠 Çeviri (MT)",
        "hub_section_stt": "🎙️ Ses Tanıma Motorları (STT — Konuşmayı Metne Döker)",
        "hub_section_stt_desc": "0 MB GPU VRAM tüketir, CPU üzerinde ultra düşük gecikmeyle çalışır.",
        "hub_section_mt": "🧠 Çeviri Motorları (MT — Metni Hedef Dile Çevirir)",
        "hub_section_mt_desc": "Metinleri doğrudan Türkçeye veya hedef dile çeviren sinir ağı modelleri.",
        "hub_custom_stt_title": "Özel Hugging Face STT Modeli İndir",
        "hub_custom_stt_desc": "Hugging Face üzerindeki bir ONNX veya Sherpa STT modelinin repo yolunu girin:",
        "hub_custom_mt_title": "Özel Hugging Face Çeviri Modeli İndir",
        "hub_custom_mt_desc": "Hugging Face platformundaki bir CTranslate2 veya ONNX modelini doğrudan indirin:",
        "hub_custom_hf_desc": "Hugging Face üzerindeki herhangi bir CTranslate2 veya ONNX modelini doğrudan indirin:",
        "hub_custom_hf_btn": "📥 Modeli İndir ve Sisteme Ekle",
        "hub_import_local_stt_btn": "📂 Bilgisayardan Yerel STT Klasörü Ekle",
        "hub_import_local_stt_desc": "Bilgisayarınızda mevcut bir ONNX/Sherpa STT model klasörünü GroundEar'e ekleyin.",
        "hub_import_local_mt_btn": "📂 Bilgisayardan Yerel Çeviri Klasörü Ekle",
        "hub_import_local_mt_desc": "Bilgisayarınızda mevcut bir CTranslate2 çeviri model klasörünü GroundEar'e ekleyin.",
        "hub_ollama_title": "Ollama Dil Modelleri (Yerel LLM)",
        "hub_ollama_status_connected": "🟢 Ollama Bağlı ({host})",
        "hub_ollama_status_disconnected": "⚪ Ollama Çalışmıyor ({host})",
        "hub_ollama_disconnected_item": "⚠️ Ollama Kapalı (Lütfen Başlatın)",
        "hub_ollama_disconnected_tip": "Ollama servisi kapalı veya yanıt vermiyor. Lütfen Ollama masaüstü uygulamasını başlatıp [🔄 Yenile] butonuna tıklayın.",
        "hub_ollama_installed_header": "Cihazınızda Tespit Edilen Modeller:",
        "hub_ollama_no_models": "Henüz yüklü Ollama modeli bulunmuyor.",
        "hub_ollama_desc": "Bilgisayarınızdaki yerel Ollama servisine yeni bir model çekin:",
        "hub_ollama_btn": "🦙 Ollama Modeli Çek (Pull)",
        "btn_add_stt_model": "➕ Yeni STT Modeli İndir / Ekle...",
        "btn_add_mt_model": "➕ Yeni Çeviri Modeli İndir / Ekle...",
        "no_stt_models_item": "⚠️ Model Yok — [➕ Yeni STT Modeli İndir / Ekle...]",
        "no_mt_models_item": "⚠️ Model Yok — [➕ Yeni Model İndir / Ekle...]",
        "import_success": "✅ Model klasörü başarıyla eklendi: {name}",
        "import_error": "❌ Model eklenemedi: Geçerli model dosyası bulunamadı",
        "placeholder_hf_repo": "Repo ID (örn: nocmt/SenseVoiceSmall-INT8-ONNX)",
        "placeholder_hf_repo_mt": "Repo ID (örn: OpenNMT/nllb-200-distilled-1.3B-ct2-int8)",
        "placeholder_folder_name": "Klasör Adı (İsteğe bağlı)",
        "placeholder_ollama_name": "Model Adı (örn: qwen2.5:3b, hymt2, gemma2:2b, llama3.2)",
        "btn_download": "📥 İndir",
        "btn_installed": "✅ Kurulu",
        "btn_cancel_dl": "⏹ İndirmeyi İptal Et",
        "hub_ollama_select_btn": "🎯 Bu Modeli Çeviri İçin Seç",
        "hub_section1_mt_title": "1. Önerilen Hazır Çeviri Modelleri",
        "hub_section1_stt_title": "1. Önerilen Hazır Ses Tanıma Modelleri",
        "hub_section_ollama_pull_title": "📥 Yeni Ollama Modeli İndir (Önerilen: qwen2.5:3b, hymt2):",

        # Kontrol Masası & Başlık
        "control_panel_title": "GroundEar - Kontrol Masası",
        "section_hw_stats": "DONANIM VE BELLEK DURUMU",
        "lbl_input_signal": "Giriş Sinyali",
        "hw_reading_stats": "Bellek durumu okunuyor...",

        # Overlay & Durumlar
        "overlay_drag_hint": "✥ Taşı",
        "overlay_locked_hint": "🔒 Kilitli (Ctrl+Alt+L)",
        "overlay_settings_btn": "⚙️ Ayarlar",
        "overlay_hide_tip": "Altyazıyı Gizle",
        "status_ready_press_start": "● HAZIR — Başlat'a basın",
        "status_stt_prep": "⏳ STT Hazırlanıyor...",
        "status_mt_prep": "⏳ MT Hazırlanıyor...",
        "status_live": "● CANLI",
        "status_model_error": "⚠️ Model Hatası — Tıklayın",
        "status_preparing": "⏳ HAZIRLANIYOR...",

        # Model Açıklamaları (STT)
        "stt_no_model_selected": "Henüz ses tanıma modeli seçilmedi. 'Model Hub' butonundan indirebilirsiniz.",
        "stt_desc_paraformer": "Alibaba Paraformer-Large: Yüksek doğrulukta deyim ve anime terimi tanıma.",
        "stt_desc_firered": "Xiaohongshu FireRedASR: AISHELL-1 %0.57 CER doğruluk lideri, GPU hızlandırmalı.",
        "stt_desc_sensevoice": "Alibaba SenseVoice-Small: Ultra düşük gecikmeli, anlık diyalog tanıma.",
        "stt_desc_whisper": "OpenAI Whisper: Çok dilli yüksek hassasiyetli konuşma tanıma.",
        "stt_desc_qwen": "Alibaba Qwen3-ASR: Müzik ve arka plan seslerine dirençli ASR motoru.",
        "stt_desc_parakeet_cpu": "NVIDIA Parakeet-TDT 0.6B: İngilizce doğruluk lideri (%5.5 WER, 0 MB VRAM, CPU).",
        "stt_desc_parakeet_gpu": "NVIDIA Parakeet-TDT 0.6B: İngilizce doğruluk lideri (CUDA GPU Hızlandırma, NVIDIA RTX).",
        "stt_desc_active": "Aktif Ses Tanıma Motoru: {engine}",

        # Model Açıklamaları (MT)
        "mt_no_model_selected": "Henüz çeviri modeli seçilmedi. 'Model Hub' butonundan indirebilirsiniz.",
        "mt_desc_ollama": "Ollama Aktif: Cihazınızdaki '{name}' modeli yerel çıkarım için devrede.",
        "mt_desc_madlad": "Google MADLAD-400 3B: Çince diyalogları akıcı, doğal Türkçeyle çevirir.",
        "mt_desc_nllb_1_3b": "Meta NLLB-200 1.3B: Ultra düşük gecikmeli, anlık Türkçe çeviri motoru.",
        "mt_desc_nllb_3_3b": "Meta NLLB-200 3.3B: Yüksek doğruluk ve geniş kelime haznesi (~3.1 GB VRAM).",
        "mt_desc_custom_api": "Harici API: Uzak sunucu (OpenAI / DeepSeek / LM Studio) bulut çıkarımı.",
        "mt_desc_nllb_600m": "Meta NLLB-200 600M: Ultra hafif CPU çeviri modu.",
        "mt_desc_qwen": "Alibaba Qwen2.5 Decoder-Only: Doğrudan akıcı diyalog çevirisi ({engine}).",
        "mt_desc_active": "Aktif Yerel Çeviri Motoru: {engine}",

        # Model Menü İsimleri
        "model_name_madlad": "📖 Google MADLAD-400 3B (Edebi & Akıcı Çeviri) [Önerilen]",
        "model_name_nllb_1_3b": "⚡ Meta NLLB-200 1.3B Pro (Ultra Hızlı Çeviri - ~60ms)",
        "model_name_nllb_3_3b": "💎 Meta NLLB-200 3.3B Ultra (~3.1GB VRAM, Üst Kalite)",
        "model_name_nllb_600m": "🍃 Meta NLLB-200 600M (Ultra Hafif - CPU Modu)",
        "model_name_qwen_1_5b": "👑 Alibaba Qwen2.5 1.5B INT8 (GPU CTranslate2)",
        "model_name_qwen_0_5b": "⚡ Alibaba Qwen2.5 0.5B INT8 (Hafif GPU Çeviri)",
        "model_name_paraformer": "🧠 Alibaba Paraformer-Large (Anime/Dizi Yüksek Doğruluk) [Önerilen]",
        "model_name_sensevoice": "⚡ Alibaba SenseVoice-Small (Ultra Hızlı - 35ms - 0 MB VRAM)",
        "model_name_whisper_turbo": "🚀 OpenAI Whisper Large-v3-Turbo (~1.6GB VRAM)",
        "model_name_whisper_small": "🎯 OpenAI Whisper-Small (CUDA INT8 - ~450MB VRAM)",
        "model_name_firered": "🔥 Xiaohongshu FireRedASR-AED (AISHELL-1 %0.57 CER Doğruluk Lideri) [Yeni]",
        "model_name_parakeet": "👑 NVIDIA Parakeet-TDT 0.6B (İngilizce Doğruluk Lideri - %5.5 WER - 0 MB VRAM / CPU)",
        "model_name_parakeet_gpu": "⚡ NVIDIA Parakeet-TDT 0.6B (İngilizce Doğruluk Lideri - CUDA GPU Hızlandırma) [Yeni]",
        "model_name_hy_mt2": "🌐 Tencent Hy-MT2 1.8B (33 Dil Native & Bağlamsal Çeviri) [Yeni]",
        "local_model_prefix": "📁 Yerel Model: {id}",

        # Model Hub Kart Açıklamaları & Altyazılar
        "hub_dialog_stt_subtitle": "Konuşma sesini ultra düşük gecikmeyle kelimelere döken yapay zeka modelleri.",
        "hub_dialog_mt_subtitle": "Metinleri doğrudan Türkçeye veya hedef dile çeviren nöral çeviri ve dil modelleri.",
        "hub_section_import_stt_title": "3. 📂 Bilgisayardan Yerel STT Klasörü Ekle (+Dosya Ekleme)",
        "hub_section_import_mt_title": "4. 📂 Bilgisayardan Yerel MT Klasörü Ekle (+Dosya Ekleme)",
        "hub_ollama_scanning": "Cihazınızdaki Ollama modelleri taranıyor...",
        "hub_ollama_detected_count": "Cihazınızda {count} adet hazır model tespit edildi (Listeden seçin):",
        "hub_ollama_no_models_hint": "Ollama servisine henüz model indirilmedi.",
        "hub_ollama_offline_hint": "Ollama servisi kapalı veya yanıt vermiyor.",
        "hub_ollama_selected_ok": "✅ '{name}' seçildi ve aktif çeviri motoru yapıldı!",

        # Preset Model Kartları
        "preset_desc_sensevoice": "Ultra hızlı (~35ms), CPU'da 0 MB VRAM ile ses tanıma [Önerilen / Başlangıç]",
        "preset_desc_paraformer": "Deyimler, anime ve karmaşık telaffuzlar için yüksek doğruluk [Önerilen]",
        "preset_desc_whisper_turbo": "Çok dilli, yüksek hassasiyetli küresel konuşma tanıma",
        "preset_desc_nllb_1_3b": "Ultra hızlı (~60ms) doğrudan Türkçe çeviri (3D Oyunlar için ideal) [Önerilen]",
        "preset_desc_madlad": "Dizi, film ve görsel romanlar için akıcı SOV Türkçe edebi çeviri [Önerilen]",
        "preset_desc_nllb_600m": "Düşük kaynaklı CPU ve eski dizüstü bilgisayarlar için hafif model",
        "preset_desc_nllb_3_3b": "Geniş sözlük ve yüksek doğruluklu nöral çeviri (~3.1 GB VRAM)",
        "preset_desc_parakeet": "İngilizce oyun ve hikaye diyalogları için lider (%5.5 WER, 0 MB VRAM, CPU) [Yeni]",

        # İndirme ve Harici Durum Mesajları
        "hub_status_downloading": "İndiriliyor: {name} (Hugging Face)...",
        "hub_status_cancelling": "⚠️ İndirme iptal ediliyor...",
        "hub_status_cancelled": "⚠️ İndirme kullanıcı tarafından iptal edildi.",
        "hub_status_installed": "✅ {name} başarıyla kuruldu!",
        "hub_status_failed": "❌ İndirme başarısız oldu{error}",
        "hub_status_ollama_pulling": "Ollama modeli indiriliyor: {name}...",
        "hub_status_ollama_ready": "✅ Ollama modeli hazır: {name}!",
        "hub_status_ollama_failed": "❌ Ollama modeli çekilemedi (Ollama açık mı?)",
        "ollama_local_tag": "(Yerel)",
        "external_api_prefix": "Harici API",
        "status_stopped": "● DURDURULDU — 'Başlat' düğmesine tıklayın",
        "single_instance_msg": "GroundEar zaten arka planda çalışıyor!\nGörev çubuğunu veya sistem tepsisini kontrol edin.",
        "tour_skip_btn": "Eğitimi Atla (Esc)",
        "tour_next_btn": "Sonraki →",
        "tour_finish_btn": "Turu Tamamla",
        "tour_hint_next": "👉 Devam etmek için tıkla",
        "tour_hint_finish": "👉 Bitirmek için tıkla",
        "tour_step_1_title": "1/6: Ses Kaynağı",
        "tour_step_1_desc": "Oyun, video veya toplantı sesini yakalamak için sistem hoparlörünü (Loopback) buradan seçin.",
        "tour_step_2_title": "2/6: Ses Düzeyi",
        "tour_step_2_desc": "Ses oynatıldığında bu çubuğun hareket ettiğini doğrulayarak ses sinyalini kontrol edin.",
        "tour_step_3_title": "3/6: VAD Profili",
        "tour_step_3_desc": "Hızlı oyun diyalogları için 'Oyun (400ms)', medya ve toplantılar için 'Doğal Akış (750ms)' seçin.",
        "tour_step_4_title": "4/6: Dil Ayarı",
        "tour_step_4_desc": "Konuşulan orijinal ses dilini ve altyazının anlık çevrileceği hedef dili buradan belirleyin.",
        "tour_step_5_title": "5/6: Altyazı Penceresi",
        "tour_step_5_desc": "Masaüstündeki şeffaf altyazı çubuğunun görünürlüğünü buradan dilediğiniz zaman açıp kapatabilirsiniz.",
        "tour_step_6_title": "6/6: Model Yöneticisi",
        "tour_step_6_desc": "Çeviriye başlamadan önce buradan gerekli konuşma tanıma ve çeviri modellerini tek tıkla indirin. Modeller indikten sonra ana ekrandaki 'Canlı Çeviriyi Başlat' butonuyla başlayabilirsiniz.",
        "tour_step_6_btn": "Anladım, Modelleri Göster",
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
        "lbl_vad_profile": "Detection Mode:",
        "vad_profile_music_anime": "🎵 Music, Anime & Cinema (Natural Flow)",
        "vad_profile_gaming": "⚡ Fast Dialogue & Gaming (Low Latency)",
        "vad_desc_music_anime": "Preserves natural speech flow; prevents mid-sentence cuts in anime, cinema, and background music.",
        "vad_desc_gaming": "Delivers rapid subtitle response for fast-paced action and competitive gaming dialogues.",
        "chk_music_mode": "🎵 Experimental: Music / Song Mode",
        "chk_music_mode_tooltip": "Bypasses VAD speech lock on music tracks and enables smart 4s chunking for song lyrics.",
        "chk_vocal_eq": "🎚️ Vocal EQ Enhancement (Bass Cut & Clarity)",
        "chk_vocal_eq_tooltip": "Suppresses drums/bass and boosts singer vocal clarity (0ms latency).",
        "chk_text_stitch": "🧵 Smart Text Stitching (Syllable & Word Joiner)",
        "chk_text_stitch_tooltip": "Merges overlapping consecutive words; prevents duplicate phrases and word splits in subtitles.",
        "chk_beam_search": "🎯 Parakeet Beam Search (Expanded Search - 4 Paths)",
        "chk_beam_search_tooltip": "Evaluates top 4 word hypotheses concurrently to improve lyric and fast-rhyme transcription accuracy.",
        "section_lang": "LANGUAGE PAIR",
        "sub_lang": "Spoken source language and target subtitle translation language.",
        "section_control": "STATUS & CONTROL",
        "btn_start": "START LIVE TRANSLATION",
        "btn_stop": "STOP LIVE TRANSLATION",
        "btn_overlay": "Subtitle Overlay",
        "btn_tour_guide": "💡 Tour Guide",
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
        "section_sub_active": "1. SUBTITLE (ACTIVE TRANSLATION)",
        "section_sub_prev": "2. SUBTITLE (PREVIOUS / SMART ROLL)",
        "lbl_sub_color": "Text Color",
        "lbl_sub_opacity": "Text Opacity",
        "btn_custom_color": "Custom...",
        "chk_compact_overlay": "Cinematic Game Mode (Hide Top Status Bar)",
        "font_size": "Font Size",
        "bg_opacity": "Window Background Opacity",
        "font_family": "Font Family",
        "chk_overlay_startup": "Show Subtitle Overlay on Startup",
        "menu_open_panel": "⚙️ Open Control Panel",
        "menu_toggle_compact": "🎮 Cinematic Game Mode",
        "menu_toggle_lock": "🔒 Click-Through Lock (Game Mode) [Ctrl+Alt+L]",
        "menu_clear_sub": "🧹 Clear Subtitles",
        "menu_hide_overlay": "✕ Hide Subtitle Overlay",
        "btn_unlock_overlay": "🔓 Unlock Subtitles (Ctrl+Alt+L)",
        "overlay_lock_banner_initial": "🔒 GAME LOCK ACTIVE · TO UNLOCK: Ctrl + Alt + L",
        "overlay_lock_banner_settled": "🔒 Locked (Unlock: Ctrl+Alt+L)",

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
        "btn_model_hub": "Model Hub",
        "btn_refresh": "🔄 Refresh",
        "hub_title": "📦 Model Hub — One-Click Model Downloader",
        "hub_title_stt": "🎙️ GroundEar — Speech Recognition (STT) Model Manager",
        "hub_title_mt": "🧠 GroundEar — Translation (MT) Model Manager",
        "hub_subtitle": "Downloaded models appear instantly in the Control Panel dropdown.",
        "hub_tab_presets": "⭐ Recommended",
        "hub_tab_hf": "🌐 Hugging Face",
        "hub_tab_ollama": "🦙 Ollama",
        "hub_tab_stt": "🎙️ Speech Recognition (STT)",
        "hub_tab_mt": "🧠 Translation (MT)",
        "hub_section_stt": "🎙️ Speech Recognition (STT — Audio to Text)",
        "hub_section_stt_desc": "Zero GPU VRAM footprint, ultra low-latency on CPU.",
        "hub_section_mt": "🧠 Translation Engines (MT — Text to Target Language)",
        "hub_section_mt_desc": "Neural network models translating transcribed text into target language.",
        "hub_custom_stt_title": "Download Custom Hugging Face STT Model",
        "hub_custom_stt_desc": "Enter the repository ID of an ONNX or Sherpa STT model from Hugging Face:",
        "hub_custom_mt_title": "Download Custom Hugging Face Translation Model",
        "hub_custom_mt_desc": "Download any CTranslate2 or ONNX translation model directly from Hugging Face:",
        "hub_custom_hf_desc": "Download any CTranslate2 or ONNX model directly from Hugging Face:",
        "hub_custom_hf_btn": "📥 Download and Add Model to System",
        "hub_import_local_stt_btn": "📂 Add Local STT Model Folder",
        "hub_import_local_stt_desc": "Add an existing local ONNX/Sherpa STT model folder to GroundEar.",
        "hub_import_local_mt_btn": "📂 Add Local MT Model Folder",
        "hub_import_local_mt_desc": "Add an existing local CTranslate2 translation model folder to GroundEar.",
        "hub_ollama_title": "Ollama Language Models (Local LLM)",
        "hub_ollama_status_connected": "🟢 Ollama Connected ({host})",
        "hub_ollama_status_disconnected": "⚪ Ollama Not Running ({host})",
        "hub_ollama_disconnected_item": "⚠️ Ollama Not Running (Please Start)",
        "hub_ollama_disconnected_tip": "Ollama service is offline or not responding. Please launch Ollama and click [🔄 Refresh].",
        "hub_ollama_installed_header": "Models Detected on Your System:",
        "hub_ollama_no_models": "No Ollama models found yet.",
        "hub_ollama_desc": "Pull a new model to your local Ollama service:",
        "hub_ollama_btn": "🦙 Pull Ollama Model",
        "btn_add_stt_model": "➕ Download / Add New STT Model...",
        "btn_add_mt_model": "➕ Download / Add New MT Model...",
        "no_stt_models_item": "⚠️ No Model — [➕ Download / Add STT Model...]",
        "no_mt_models_item": "⚠️ No Model — [➕ Download / Add MT Model...]",
        "import_success": "✅ Model folder added successfully: {name}",
        "import_error": "❌ Failed to add model: No valid model files found",
        "placeholder_hf_repo": "Repo ID (e.g.: nocmt/SenseVoiceSmall-INT8-ONNX)",
        "placeholder_hf_repo_mt": "Repo ID (e.g.: OpenNMT/nllb-200-distilled-1.3B-ct2-int8)",
        "placeholder_folder_name": "Folder Name (Optional)",
        "placeholder_ollama_name": "Model Name (e.g.: qwen2.5:3b, hymt2, gemma2:2b, llama3.2)",
        "btn_download": "📥 Download",
        "btn_installed": "✅ Installed",
        "btn_cancel_dl": "⏹ Cancel Download",
        "hub_ollama_select_btn": "🎯 Select This Model for Translation",
        "hub_section1_mt_title": "1. Recommended Preset Translation Models",
        "hub_section1_stt_title": "1. Recommended Preset Speech Recognition Models",
        "hub_section_ollama_pull_title": "📥 Pull New Ollama Model (Recommended: qwen2.5:3b, hymt2):",

        # Control Panel & Headers
        "control_panel_title": "GroundEar - Control Panel",
        "section_hw_stats": "HARDWARE & MEMORY STATUS",
        "lbl_input_signal": "Input Signal",
        "hw_reading_stats": "Reading memory status...",

        # Overlay & Statuses
        "overlay_drag_hint": "✥ Drag",
        "overlay_locked_hint": "🔒 Locked (Ctrl+Alt+L)",
        "overlay_settings_btn": "⚙️ Settings",
        "overlay_hide_tip": "Hide Subtitles",
        "status_ready_press_start": "● READY — Press Start",
        "status_stt_prep": "⏳ Preparing STT...",
        "status_mt_prep": "⏳ Preparing MT...",
        "status_live": "● LIVE",
        "status_model_error": "⚠️ Model Error — Click",
        "status_preparing": "⏳ PREPARING...",

        # Model Descriptions (STT)
        "stt_no_model_selected": "No speech recognition model selected yet. You can download one from 'Model Hub'.",
        "stt_desc_paraformer": "Alibaba Paraformer-Large: High accuracy idiom and anime term recognition.",
        "stt_desc_firered": "Xiaohongshu FireRedASR: AISHELL-1 0.57% CER accuracy leader, GPU accelerated.",
        "stt_desc_sensevoice": "Alibaba SenseVoice-Small: Ultra low latency instant dialogue recognition.",
        "stt_desc_whisper": "OpenAI Whisper: Multilingual high-accuracy speech recognition.",
        "stt_desc_qwen": "Alibaba Qwen3-ASR: Noise and music resistant ASR engine.",
        "stt_desc_parakeet_cpu": "NVIDIA Parakeet-TDT 0.6B: English accuracy leader (5.5% WER, 0 MB VRAM, CPU mode).",
        "stt_desc_parakeet_gpu": "NVIDIA Parakeet-TDT 0.6B: English accuracy leader (CUDA GPU Accelerated, NVIDIA RTX).",
        "stt_desc_active": "Active Speech Recognition Engine: {engine}",

        # Model Descriptions (MT)
        "mt_no_model_selected": "No translation model selected yet. You can download one from 'Model Hub'.",
        "mt_desc_ollama": "Ollama Active: Local '{name}' model is active for inference.",
        "mt_desc_madlad": "Google MADLAD-400 3B: Translates dialogues into fluent, natural text.",
        "mt_desc_nllb_1_3b": "Meta NLLB-200 1.3B: Ultra low-latency instant neural translation engine.",
        "mt_desc_nllb_3_3b": "Meta NLLB-200 3.3B: High accuracy and extensive vocabulary (~3.1 GB VRAM).",
        "mt_desc_custom_api": "External API: Remote server (OpenAI / DeepSeek / LM Studio) cloud inference.",
        "mt_desc_nllb_600m": "Meta NLLB-200 600M: Ultra-lightweight CPU translation mode.",
        "mt_desc_qwen": "Alibaba Qwen2.5 Decoder-Only: Direct fluent dialogue translation ({engine}).",
        "mt_desc_active": "Active Local Translation Engine: {engine}",

        # Model Menu Display Names
        "model_name_madlad": "📖 Google MADLAD-400 3B (Literary & Fluent Translation) [Recommended]",
        "model_name_nllb_1_3b": "⚡ Meta NLLB-200 1.3B Pro (Ultra Fast Translation - ~60ms)",
        "model_name_nllb_3_3b": "💎 Meta NLLB-200 3.3B Ultra (~3.1GB VRAM, High Quality)",
        "model_name_nllb_600m": "🍃 Meta NLLB-200 600M (Ultra Lightweight - CPU Mode)",
        "model_name_qwen_1_5b": "👑 Alibaba Qwen2.5 1.5B INT8 (GPU CTranslate2)",
        "model_name_qwen_0_5b": "⚡ Alibaba Qwen2.5 0.5B INT8 (Lightweight GPU Translation)",
        "model_name_paraformer": "🧠 Alibaba Paraformer-Large (High Accuracy Idioms/Anime) [Recommended]",
        "model_name_sensevoice": "⚡ Alibaba SenseVoice-Small (Ultra Fast - 35ms - 0 MB VRAM)",
        "model_name_whisper_turbo": "🚀 OpenAI Whisper Large-v3-Turbo (~1.6GB VRAM)",
        "model_name_whisper_small": "🎯 OpenAI Whisper-Small (CUDA INT8 - ~450MB VRAM)",
        "model_name_firered": "🔥 Xiaohongshu FireRedASR-AED (AISHELL-1 0.57% CER Accuracy Leader) [New]",
        "model_name_parakeet": "👑 NVIDIA Parakeet-TDT 0.6B (English Accuracy Leader - 5.5% WER - 0 MB VRAM / CPU)",
        "model_name_parakeet_gpu": "⚡ NVIDIA Parakeet-TDT 0.6B (English Accuracy Leader - CUDA GPU Accelerated) [New]",
        "model_name_hy_mt2": "🌐 Tencent Hy-MT2 1.8B (33 Languages Native & Contextual) [New]",
        "local_model_prefix": "📁 Local Model: {id}",

        # Model Hub Card Descriptions & Subtitles
        "hub_dialog_stt_subtitle": "AI models transcribing speech into text with ultra-low latency.",
        "hub_dialog_mt_subtitle": "Neural translation and language models translating text directly into target language.",
        "hub_section_import_stt_title": "3. 📂 Add Local STT Model Folder (+Add Files)",
        "hub_section_import_mt_title": "4. 📂 Add Local MT Model Folder (+Add Files)",
        "hub_ollama_scanning": "Scanning local Ollama models on your system...",
        "hub_ollama_detected_count": "Found {count} ready model(s) on your system (Select from list):",
        "hub_ollama_no_models_hint": "No models downloaded to Ollama service yet.",
        "hub_ollama_offline_hint": "Ollama service is offline or not responding.",
        "hub_ollama_selected_ok": "✅ '{name}' selected and set as active translation engine!",

        # Preset Model Cards
        "preset_desc_sensevoice": "Ultra-fast (~35ms), 0 MB GPU VRAM on CPU [Recommended / Starter]",
        "preset_desc_paraformer": "High accuracy for idioms, anime, and complex terms [Recommended]",
        "preset_desc_whisper_turbo": "Multilingual, high-accuracy global speech recognition",
        "preset_desc_nllb_1_3b": "Ultra-fast (~60ms) direct translation (Ideal for 3D games) [Recommended]",
        "preset_desc_madlad": "Fluent literary translation for shows, movies, and visual novels [Recommended]",
        "preset_desc_nllb_600m": "Lightweight model for low-spec CPUs and older laptops",
        "preset_desc_nllb_3_3b": "Extensive vocabulary and high-accuracy neural translation (~3.1 GB VRAM)",
        "preset_desc_parakeet": "Top-tier English game & story dialogue recognition (5.5% WER, 0 MB VRAM, CPU) [New]",

        # Download & External Status Messages
        "hub_status_downloading": "Downloading: {name} (Hugging Face)...",
        "hub_status_cancelling": "⚠️ Cancelling download...",
        "hub_status_cancelled": "⚠️ Download cancelled by user.",
        "hub_status_installed": "✅ {name} installed successfully!",
        "hub_status_failed": "❌ Download failed{error}",
        "hub_status_ollama_pulling": "Pulling Ollama model: {name}...",
        "hub_status_ollama_ready": "✅ Ollama model ready: {name}!",
        "hub_status_ollama_failed": "❌ Failed to pull Ollama model (Is Ollama running?)",
        "ollama_local_tag": "(Local)",
        "external_api_prefix": "External API",
        "status_stopped": "● STOPPED — Click 'Start' to resume",
        "single_instance_msg": "GroundEar is already running in the background!\nPlease check your taskbar or system tray.",
        "tour_skip_btn": "Skip Tour (Esc)",
        "tour_next_btn": "Next →",
        "tour_finish_btn": "Finish Tour",
        "tour_hint_next": "👉 Click to continue",
        "tour_hint_finish": "👉 Click to finish",
        "tour_step_1_title": "1/6: Audio Source",
        "tour_step_1_desc": "Select your system speaker (Loopback) here to capture game, video, or online meeting audio.",
        "tour_step_2_title": "2/6: Input Signal",
        "tour_step_2_desc": "Verify that this meter moves when audio plays to confirm signal capture.",
        "tour_step_3_title": "3/6: VAD Profile",
        "tour_step_3_desc": "Choose 'Gaming (400ms)' for rapid dialogue, or 'Natural Flow (750ms)' for media, anime, and meetings.",
        "tour_step_4_title": "4/6: Language Pair",
        "tour_step_4_desc": "Select the spoken source language and your target subtitle language here.",
        "tour_step_5_title": "5/6: Subtitle Overlay",
        "tour_step_5_desc": "Show or hide the transparent desktop subtitle HUD anytime from here.",
        "tour_step_6_title": "6/6: Model Hub",
        "tour_step_6_desc": "Download your speech recognition and translation models with one click before starting. Once installed, press 'Start Live Translation' on the main tab.",
        "tour_step_6_btn": "Got It, Show Models",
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
