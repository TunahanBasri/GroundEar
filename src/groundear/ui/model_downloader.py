"""
GroundEar :: Model İndirici ve Yönetici Pop-up Pencereleri
=============================================================================
Kullanıcı deneyimini sadeleştirmek ve model karmaşasını önlemek için iki
tamamen bağımsız pop-up pencere sunar:
1. STTDownloaderDialog (1x3 Düzeni):
   • 1. Önerilen Hazır STT Modelleri (SenseVoice, Paraformer, Whisper Turbo)
   • 2. Hugging Face'den Özel STT Modeli İndir
   • 3. 📂 Bilgisayardan Yerel STT Klasörü Ekle (+Dosya Ekleme)

2. MTDownloaderDialog (1x4 Düzeni):
   • 1. Önerilen Hazır Çeviri Modelleri (NLLB 1.3B, MADLAD 3B, NLLB 600M, NLLB 3.3B)
   • 2. 🦙 Ollama Modelleri (Durum, [🔄 Yenile], Yüklü Modeller, Yeni Çek / Pull)
   • 3. Hugging Face'den Özel MT Modeli İndir
   • 4. 📂 Bilgisayardan Yerel MT Klasörü Ekle (+Dosya Ekleme)
"""

import os
import sys
import threading
from pathlib import Path
from typing import Optional, Dict

try:
    from PySide6.QtCore import Qt, Signal, QTimer
    from PySide6.QtWidgets import (
        QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
        QPushButton, QLineEdit, QProgressBar,
        QScrollArea, QFrame, QMessageBox, QFileDialog,
        QComboBox, QSizePolicy
    )
    from PySide6.QtGui import QColor, QFont
    HAS_GUI = True
except ImportError:
    HAS_GUI = False
    class QDialog:
        def __init__(self, *args, **kwargs): pass
    def Signal(*args, **kwargs):
        return None

from groundear.core.model_manager import (
    AVAILABLE_PRESET_MODELS,
    get_installed_local_models,
    get_installed_ollama_models,
    download_hf_model,
    pull_ollama_model,
    import_local_model_folder
)

from .theme import (
    THEME_BG, THEME_SURFACE, THEME_ELEVATED, THEME_ACCENT_BLUE,
    THEME_ACCENT_GREEN, THEME_TEXT, THEME_TEXT_MUTED
)
from groundear.ui.i18n import t

PRESET_DESC_MAP = {
    "sensevoice": "preset_desc_sensevoice",
    "paraformer": "preset_desc_paraformer",
    "whisper-large-v3-turbo": "preset_desc_whisper_turbo",
    "nllb_ct2_1.3b": "preset_desc_nllb_1_3b",
    "madlad400_3b_ct2": "preset_desc_madlad",
    "nllb_ct2_600m": "preset_desc_nllb_600m",
    "nllb_ct2_3.3b": "preset_desc_nllb_3_3b",
}


class BaseDownloaderDialog(QDialog):
    """Ortak karanlık tema, indirme iş parçacığı ve ilerleme kontrol tabanı."""
    model_installed_signal = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_downloading = False
        self.cancel_event = threading.Event()
        self._preset_buttons: Dict[str, QPushButton] = {}

        self.setStyleSheet(f"""
            QDialog {{
                background-color: #0e0e12;
                color: #ffffff;
                font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, sans-serif;
            }}
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollArea > QWidget > QWidget {{
                background-color: transparent;
            }}
            QWidget#scrollContent {{
                background-color: transparent;
            }}
            /* 1. Katman: Bölüm Kartları */
            QFrame#sectionCard {{
                background-color: #16161c;
                border: 1px solid #2c2c38;
                border-radius: 10px;
                padding: 16px;
                margin-bottom: 12px;
            }}
            /* Model Öğeleri (Bölüm 1) */
            QFrame#cardItem {{
                background-color: #202028;
                border: 1px solid #3a3a48;
                border-radius: 8px;
                padding: 10px 14px;
            }}
            /* 2. Katman: Inputlar ve Seçim Kutuları */
            QLineEdit, QComboBox {{
                background-color: #24242e;
                border: 1px solid #48485a;
                border-radius: 7px;
                padding: 8px 12px;
                color: #ffffff;
                font-size: 13px;
                min-height: 22px;
                placeholder-text-color: #9ca3af;
            }}
            QLineEdit:hover, QComboBox:hover {{
                background-color: #2b2b38;
                border: 1px solid #606078;
            }}
            QLineEdit:focus, QComboBox:focus {{
                background-color: #2f2f3d;
                border: 1.5px solid #8b8ba7;
                outline: none;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox QAbstractItemView {{
                background-color: #1e1e26;
                border: 1px solid #48485a;
                selection-background-color: #2f2f3d;
                selection-color: #ffffff;
                color: #ffffff;
                border-radius: 7px;
                padding: 4px;
                outline: none;
            }}
            /* 3. Katman: Butonlar */
            QPushButton {{
                background-color: #262632;
                border: 1px solid #45455a;
                border-radius: 7px;
                padding: 7px 14px;
                color: #ffffff;
                font-weight: 600;
                font-size: 12px;
                min-height: 20px;
            }}
            QPushButton:hover {{
                background-color: #323242;
                border: 1px solid #5a5a75;
                color: #ffffff;
            }}
            QPushButton:pressed {{
                background-color: #1e1e28;
            }}
            QPushButton:focus {{
                border: 1.5px solid #8b8ba7;
                outline: none;
            }}
            QPushButton#btnDisabled {{
                background-color: #1a2e22;
                color: #30D158;
                border: 1px solid #234e34;
                border-radius: 7px;
                padding: 7px 14px;
                font-weight: 600;
            }}
            QPushButton#btnCancel {{
                background-color: #262632;
                color: #EF4444;
                border: 1px solid #7F1D1D;
                border-radius: 7px;
                padding: 7px 16px;
                font-weight: 600;
            }}
            QPushButton#btnCancel:hover {{
                background-color: #7F1D1D;
                color: #FFFFFF;
            }}
            QProgressBar {{
                background-color: #202028;
                border: 1px solid #3a3a48;
                border-radius: 4px;
                height: 8px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: #6366f1;
                border-radius: 4px;
            }}
            QScrollBar:vertical {{
                background-color: #0e0e12;
                width: 8px;
                border-radius: 4px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background-color: #2c2c38;
                border-radius: 4px;
                min-height: 24px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: #48485a;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)

    def open_category(self, category: str = "stt"):
        """Geriye dönük uyumluluk yöntemi."""
        pass

    def _create_section_header(self, title_text: str, subtitle_text: str, color_hex: str) -> QWidget:
        sec_widget = QWidget()
        sec_layout = QVBoxLayout(sec_widget)
        sec_layout.setContentsMargins(2, 6, 2, 4)
        sec_layout.setSpacing(2)
        lbl_title = QLabel(title_text)
        lbl_title.setStyleSheet(f"font-size: 13px; font-weight: bold; color: {color_hex};")
        lbl_sub = QLabel(subtitle_text)
        lbl_sub.setStyleSheet("font-size: 11px; color: #CBD5E1;")
        sec_layout.addWidget(lbl_title)
        sec_layout.addWidget(lbl_sub)
        return sec_widget

    def _create_model_card(self, model: dict, installed_models: list) -> QFrame:
        card = QFrame()
        card.setObjectName("cardItem")
        card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        c_layout = QHBoxLayout(card)
        c_layout.setContentsMargins(10, 10, 10, 10)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(3)

        is_stt = model.get("category") == "stt"
        badge = "🎙️ STT" if is_stt else "🧠 MT"
        badge_color = "#38BDF8" if is_stt else "#C084FC"

        lbl_name = QLabel(
            f"<span style='color: {badge_color}; font-weight: bold;'>[{badge}]</span> "
            f"<b>{model['name']}</b> "
            f"<span style='color: #94A3B8;'>({model['size_str']})</span>"
        )
        lbl_name.setStyleSheet(f"color: {THEME_TEXT}; font-size: 13px;")
        desc_key = PRESET_DESC_MAP.get(model['id'])
        desc_text = t(desc_key) if desc_key else model.get('description', '')
        lbl_desc = QLabel(desc_text)
        lbl_desc.setStyleSheet("color: #CBD5E1; font-size: 11px;")
        lbl_desc.setWordWrap(True)
        info_layout.addWidget(lbl_name)
        info_layout.addWidget(lbl_desc)

        c_layout.addLayout(info_layout, 1)

        is_installed = model['id'] in installed_models
        btn = QPushButton(t("btn_installed") if is_installed else t("btn_download"))
        btn.setObjectName("btnDisabled" if is_installed else "btnDownload")
        btn.setEnabled(not is_installed)
        if not is_installed:
            btn.clicked.connect(lambda _, m=model: self._start_hf_download(m['repo_id'], m['id'], m['category']))

        self._preset_buttons[model['id']] = btn
        c_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignVCenter)
        return card

    def _refresh_installed_status(self):
        """Tüm ön tanımlı kartların kurulu durumunu anında tazeler."""
        installed_local = get_installed_local_models()
        installed_all = set(installed_local.get("stt", []) + installed_local.get("mt", []))
        for m_id, btn in self._preset_buttons.items():
            if m_id in installed_all:
                btn.setText(t("btn_installed"))
                btn.setObjectName("btnDisabled")
                btn.setEnabled(False)
                btn.style().unpolish(btn)
                btn.style().polish(btn)

    def _cancel_download(self):
        self.cancel_event.set()
        if hasattr(self, "btn_cancel"):
            self.btn_cancel.setEnabled(False)
        self.lbl_status.setText(t("hub_status_cancelling"))

    def _set_status(self, text: str, is_busy: bool = False):
        self.lbl_status.setText(text)
        if is_busy:
            self.progress_bar.show()
            self.btn_cancel.show()
            self.btn_cancel.setEnabled(True)
        else:
            self.progress_bar.hide()
            self.btn_cancel.hide()

    def _start_hf_download(self, repo_id: str, folder_name: str, category: str):
        if self.is_downloading:
            return
        self.is_downloading = True
        self.cancel_event.clear()
        self._set_status(t("hub_status_downloading", name=folder_name), is_busy=True)

        last_error = []
        def on_status(s):
            if any(k in s for k in ("Hata:", "Error:", "hatası:", "Unauthorized", "401", "404")):
                last_error.append(s)
            print(f"[ModelHub] {s}")

        def worker():
            success = download_hf_model(
                repo_id=repo_id,
                target_folder_name=folder_name,
                category=category,
                status_callback=on_status,
                cancel_event=self.cancel_event
            )
            self.is_downloading = False
            if self.cancel_event.is_set():
                self._set_status(t("hub_status_cancelled"), is_busy=False)
            elif success:
                self._set_status(t("hub_status_installed", name=folder_name), is_busy=False)
                self.model_installed_signal.emit(folder_name)
                QTimer.singleShot(0, self._refresh_installed_status)
            else:
                err_text = f": {last_error[-1][:80]}" if last_error else ""
                self._set_status(t("hub_status_failed", error=err_text), is_busy=False)

        threading.Thread(target=worker, daemon=True).start()

    def _import_local_folder(self, category: str):
        dlg_title = t("hub_import_local_stt_btn") if category == "stt" else t("hub_import_local_mt_btn")
        chosen_dir = QFileDialog.getExistingDirectory(self, dlg_title)
        if not chosen_dir:
            return

        added_name = import_local_model_folder(Path(chosen_dir), category=category)
        if added_name:
            self._set_status(t("import_success", name=added_name), is_busy=False)
            self.model_installed_signal.emit(added_name)
            self._refresh_installed_status()
        else:
            self._set_status(t("import_error"), is_busy=False)


# ══════════════════════════════════════════════════════════════════════════════
# 1. 🎙️ SES TANIMA (STT) POP-UP PENCERESİ (1x3 DÜZENİ)
# ══════════════════════════════════════════════════════════════════════════════
class STTDownloaderDialog(BaseDownloaderDialog):
    """
    Sadece Ses Tanıma (STT) modellerine özel 1x3 düzeninde pop-up penceresi:
    1. Önerilen Hazır Modeller (SenseVoice, Paraformer, Whisper Turbo)
    2. Hugging Face'den Özel STT Modeli İndir
    3. 📂 Bilgisayardan Yerel STT Klasörü Ekle (+Dosya Ekleme)
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("hub_title_stt"))
        self.resize(640, 620)
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(12)

        title = QLabel(t("hub_title_stt"))
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {THEME_TEXT};")
        subtitle = QLabel(t("hub_dialog_stt_subtitle"))
        subtitle.setStyleSheet("font-size: 12px; color: #9ca3af;")
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content.setObjectName("scrollContent")
        l_c = QVBoxLayout(content)
        l_c.setContentsMargins(0, 4, 0, 4)
        l_c.setSpacing(16)

        # ── 1. Önerilen Hazır Modeller Kartı ────────────────────────
        sec1_card = QFrame()
        sec1_card.setObjectName("sectionCard")
        sec1_card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        l_s1 = QVBoxLayout(sec1_card)
        l_s1.setContentsMargins(16, 16, 16, 16)
        l_s1.setSpacing(12)

        lbl_s1_title = QLabel(t("hub_section1_stt_title"))
        lbl_s1_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        lbl_s1_desc = QLabel(t("hub_section_stt_desc"))
        lbl_s1_desc.setStyleSheet("color: #9ca3af; font-size: 11px;")
        lbl_s1_desc.setWordWrap(True)
        l_s1.addWidget(lbl_s1_title)
        l_s1.addWidget(lbl_s1_desc)

        installed_local = get_installed_local_models().get("stt", [])
        for model in AVAILABLE_PRESET_MODELS:
            if model.get("category") == "stt":
                l_s1.addWidget(self._create_model_card(model, installed_local))

        l_c.addWidget(sec1_card)

        # ── 2. Hugging Face'den Özel STT Modeli İndir ───────────────
        hf_card = QFrame()
        hf_card.setObjectName("sectionCard")
        hf_card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        l_h = QVBoxLayout(hf_card)
        l_h.setContentsMargins(16, 16, 16, 16)
        l_h.setSpacing(12)

        lbl_hf_title = QLabel(f"2. {t('hub_custom_stt_title')}")
        lbl_hf_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        lbl_hf_desc = QLabel(t("hub_custom_stt_desc"))
        lbl_hf_desc.setStyleSheet("color: #9ca3af; font-size: 11px;")
        lbl_hf_desc.setWordWrap(True)
        l_h.addWidget(lbl_hf_title)
        l_h.addWidget(lbl_hf_desc)

        self.txt_stt_repo = QLineEdit()
        self.txt_stt_repo.setPlaceholderText(t("placeholder_hf_repo"))
        self.txt_stt_folder = QLineEdit()
        self.txt_stt_folder.setPlaceholderText(t("placeholder_folder_name"))
        l_h.addWidget(self.txt_stt_repo)
        l_h.addWidget(self.txt_stt_folder)

        btn_hf_dl = QPushButton(t("hub_custom_hf_btn"))
        btn_hf_dl.clicked.connect(self._start_custom_hf_download)
        l_h.addWidget(btn_hf_dl)
        l_c.addWidget(hf_card)

        # ── 3. 📂 Bilgisayardan Yerel STT Klasörü Ekle ──────────────
        loc_card = QFrame()
        loc_card.setObjectName("sectionCard")
        loc_card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        l_loc = QVBoxLayout(loc_card)
        l_loc.setContentsMargins(16, 16, 16, 16)
        l_loc.setSpacing(12)

        lbl_loc_title = QLabel(t("hub_section_import_stt_title"))
        lbl_loc_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        lbl_loc_desc = QLabel(t("hub_import_local_stt_desc"))
        lbl_loc_desc.setStyleSheet("color: #9ca3af; font-size: 11px;")
        lbl_loc_desc.setWordWrap(True)
        l_loc.addWidget(lbl_loc_title)
        l_loc.addWidget(lbl_loc_desc)

        btn_loc = QPushButton(t("hub_import_local_stt_btn"))
        btn_loc.clicked.connect(lambda: self._import_local_folder("stt"))
        l_loc.addWidget(btn_loc)
        l_c.addWidget(loc_card)

        l_c.addStretch()
        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        # Durum ve İlerleme
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.hide()
        main_layout.addWidget(self.progress_bar)

        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet(f"color: {THEME_ACCENT_GREEN}; font-size: 12px; font-weight: bold;")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.lbl_status)

        self.btn_cancel = QPushButton(t("btn_cancel_dl"))
        self.btn_cancel.setObjectName("btnCancel")
        self.btn_cancel.hide()
        self.btn_cancel.clicked.connect(self._cancel_download)
        main_layout.addWidget(self.btn_cancel, alignment=Qt.AlignmentFlag.AlignCenter)

    def _start_custom_hf_download(self):
        repo_id = self.txt_stt_repo.text().strip()
        if not repo_id:
            return
        folder_name = self.txt_stt_folder.text().strip() or repo_id.split("/")[-1]
        self._start_hf_download(repo_id, folder_name, "stt")


# ══════════════════════════════════════════════════════════════════════════════
# 2. 🧠 ÇEVİRİ (MT) POP-UP PENCERESİ (1x4 DÜZENİ)
# ══════════════════════════════════════════════════════════════════════════════
class MTDownloaderDialog(BaseDownloaderDialog):
    """
    Sadece Çeviri (MT) modellerine özel 1x4 düzeninde pop-up penceresi:
    1. Önerilen Hazır Modeller (NLLB 1.3B, MADLAD 3B, NLLB 600M, NLLB 3.3B)
    2. 🦙 Ollama Yerel Modelleri (Durum, [🔄 Yenile], Yüklü Modeller, Yeni Çek / Pull)
    3. Hugging Face'den Özel MT Modeli İndir
    4. 📂 Bilgisayardan Yerel MT Klasörü Ekle (+Dosya Ekleme)
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("hub_title_mt"))
        self.resize(640, 680)
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(12)

        title = QLabel(t("hub_title_mt"))
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {THEME_TEXT};")
        subtitle = QLabel(t("hub_dialog_mt_subtitle"))
        subtitle.setStyleSheet("font-size: 12px; color: #9ca3af;")
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        content.setObjectName("scrollContent")
        l_c = QVBoxLayout(content)
        l_c.setContentsMargins(0, 4, 0, 4)
        l_c.setSpacing(16)

        # ── 1. Önerilen Hazır Modeller Kartı ────────────────────────
        sec1_card = QFrame()
        sec1_card.setObjectName("sectionCard")
        sec1_card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        l_s1 = QVBoxLayout(sec1_card)
        l_s1.setContentsMargins(16, 16, 16, 16)
        l_s1.setSpacing(12)

        lbl_s1_title = QLabel(t("hub_section1_mt_title"))
        lbl_s1_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        lbl_s1_desc = QLabel(t("hub_section_mt_desc"))
        lbl_s1_desc.setStyleSheet("color: #9ca3af; font-size: 11px;")
        lbl_s1_desc.setWordWrap(True)
        l_s1.addWidget(lbl_s1_title)
        l_s1.addWidget(lbl_s1_desc)

        installed_local = get_installed_local_models().get("mt", [])
        for model in AVAILABLE_PRESET_MODELS:
            if model.get("category") == "mt":
                l_s1.addWidget(self._create_model_card(model, installed_local))

        l_c.addWidget(sec1_card)

        # ── 2. 🦙 Ollama Yerel Modelleri Kartı ─────────────────────────────
        ollama_card = QFrame()
        ollama_card.setObjectName("sectionCard")
        ollama_card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        l_oc = QVBoxLayout(ollama_card)
        l_oc.setContentsMargins(16, 16, 16, 16)
        l_oc.setSpacing(12)

        ollama_head = QHBoxLayout()
        ollama_head.setContentsMargins(0, 0, 0, 0)
        lbl_ollama_title = QLabel(f"2. {t('hub_ollama_title')}")
        lbl_ollama_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        self.btn_refresh_ollama = QPushButton(t("btn_refresh"))
        self.btn_refresh_ollama.clicked.connect(self._check_ollama_status)
        ollama_head.addWidget(lbl_ollama_title)
        ollama_head.addStretch()
        ollama_head.addWidget(self.btn_refresh_ollama)
        l_oc.addLayout(ollama_head)

        self.lbl_ollama_status = QLabel("...")
        self.lbl_ollama_status.setStyleSheet("font-size: 12px;")
        l_oc.addWidget(self.lbl_ollama_status)

        # 1. Tespit Edilen Modeller ve Hızlı Seçim
        self.lbl_ollama_count = QLabel(t("hub_ollama_scanning"))
        self.lbl_ollama_count.setStyleSheet("color: #E2E8F0; font-size: 12px; font-weight: 600; margin-top: 2px;")
        l_oc.addWidget(self.lbl_ollama_count)

        select_row = QHBoxLayout()
        select_row.setSpacing(10)
        self.combo_ollama_models = QComboBox()
        self.combo_ollama_models.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo_ollama_models.setAccessibleName("Kurulu Ollama Modelleri")
        self.combo_ollama_models.setAccessibleDescription("Cihazınızda tespit edilen yerel Ollama modelleri arasından seçim yapın.")
        self.combo_ollama_models.activated.connect(lambda idx: self._apply_selected_ollama())

        self.btn_select_ollama = QPushButton(t("hub_ollama_select_btn"))
        self.btn_select_ollama.setAccessibleName("Seçili Ollama Modelini Aktif Et")
        self.btn_select_ollama.clicked.connect(self._apply_selected_ollama)

        select_row.addWidget(self.combo_ollama_models, 1)
        select_row.addWidget(self.btn_select_ollama)
        l_oc.addLayout(select_row)

        self.lbl_ollama_feedback = QLabel("")
        self.lbl_ollama_feedback.setStyleSheet("color: #30D158; font-size: 12px; font-weight: bold;")
        self.lbl_ollama_feedback.hide()
        l_oc.addWidget(self.lbl_ollama_feedback)

        # Ayırıcı Çizgi (border-top: 1px solid #282832, margin-top: 16px, padding-top: 16px)
        sep_ollama = QFrame()
        sep_ollama.setFrameShape(QFrame.Shape.HLine)
        sep_ollama.setFrameShadow(QFrame.Shadow.Plain)
        sep_ollama.setStyleSheet("background-color: #282832; max-height: 1px; min-height: 1px; border: none; margin-top: 10px; margin-bottom: 6px;")
        l_oc.addWidget(sep_ollama)

        # 2. Yeni Model İndir (Pull)
        lbl_pull_title = QLabel(t("hub_section_ollama_pull_title"))
        lbl_pull_title.setStyleSheet("color: #E2E8F0; font-size: 12px; font-weight: 600;")
        l_oc.addWidget(lbl_pull_title)

        pull_row = QHBoxLayout()
        pull_row.setSpacing(10)
        self.txt_ollama_name = QLineEdit()
        self.txt_ollama_name.setPlaceholderText(t("placeholder_ollama_name"))
        btn_ollama_dl = QPushButton(t("hub_ollama_btn"))
        btn_ollama_dl.clicked.connect(self._start_ollama_pull)
        pull_row.addWidget(self.txt_ollama_name, 1)
        pull_row.addWidget(btn_ollama_dl)
        l_oc.addLayout(pull_row)
        l_c.addWidget(ollama_card)

        # ── 3. Hugging Face'den Özel MT Modeli İndir ───────────────
        hf_card = QFrame()
        hf_card.setObjectName("sectionCard")
        hf_card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        l_h = QVBoxLayout(hf_card)
        l_h.setContentsMargins(16, 16, 16, 16)
        l_h.setSpacing(12)

        lbl_hf_title = QLabel(f"3. {t('hub_custom_mt_title')}")
        lbl_hf_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        lbl_hf_desc = QLabel(t("hub_custom_mt_desc"))
        lbl_hf_desc.setStyleSheet("color: #9ca3af; font-size: 11px;")
        lbl_hf_desc.setWordWrap(True)
        l_h.addWidget(lbl_hf_title)
        l_h.addWidget(lbl_hf_desc)

        self.txt_mt_repo = QLineEdit()
        self.txt_mt_repo.setPlaceholderText(t("placeholder_hf_repo_mt"))
        self.txt_mt_folder = QLineEdit()
        self.txt_mt_folder.setPlaceholderText(t("placeholder_folder_name"))
        l_h.addWidget(self.txt_mt_repo)
        l_h.addWidget(self.txt_mt_folder)

        btn_hf_dl = QPushButton(t("hub_custom_hf_btn"))
        btn_hf_dl.clicked.connect(self._start_custom_hf_download)
        l_h.addWidget(btn_hf_dl)
        l_c.addWidget(hf_card)

        # ── 4. 📂 Bilgisayardan Yerel MT Klasörü Ekle ──────────────
        loc_card = QFrame()
        loc_card.setObjectName("sectionCard")
        loc_card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        l_loc = QVBoxLayout(loc_card)
        l_loc.setContentsMargins(16, 16, 16, 16)
        l_loc.setSpacing(12)

        lbl_loc_title = QLabel(t("hub_section_import_mt_title"))
        lbl_loc_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF;")
        lbl_loc_desc = QLabel(t("hub_import_local_mt_desc"))
        lbl_loc_desc.setStyleSheet("color: #9ca3af; font-size: 11px;")
        lbl_loc_desc.setWordWrap(True)
        l_loc.addWidget(lbl_loc_title)
        l_loc.addWidget(lbl_loc_desc)

        btn_loc = QPushButton(t("hub_import_local_mt_btn"))
        btn_loc.clicked.connect(lambda: self._import_local_folder("mt"))
        l_loc.addWidget(btn_loc)
        l_c.addWidget(loc_card)

        l_c.addStretch()
        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        # Durum ve İlerleme
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.hide()
        main_layout.addWidget(self.progress_bar)

        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet(f"color: {THEME_ACCENT_GREEN}; font-size: 12px; font-weight: bold;")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.lbl_status)

        self.btn_cancel = QPushButton(t("btn_cancel_dl"))
        self.btn_cancel.setObjectName("btnCancel")
        self.btn_cancel.hide()
        self.btn_cancel.clicked.connect(self._cancel_download)
        main_layout.addWidget(self.btn_cancel, alignment=Qt.AlignmentFlag.AlignCenter)

        # Ollama durumunu arka planda sorgula
        QTimer.singleShot(100, self._check_ollama_status)

    def _check_ollama_status(self):
        """Ollama yerel servisini yoklar ve kurulu modelleri arayüzde gösterir."""
        host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
        try:
            import requests
            res = requests.get(f"{host.rstrip('/')}/api/tags", timeout=0.3)
            if res.status_code == 200:
                self.lbl_ollama_status.setText(t("hub_ollama_status_connected", host=host))
                self.lbl_ollama_status.setStyleSheet("color: #30D158; font-size: 12px; font-weight: bold;")
                models = [m.get("name") for m in res.json().get("models", []) if m.get("name")]
                self.combo_ollama_models.blockSignals(True)
                self.combo_ollama_models.clear()
                if models:
                    for m in models:
                        self.combo_ollama_models.addItem(f"🦙 {m}", m)
                    self.combo_ollama_models.setEnabled(True)
                    self.btn_select_ollama.setEnabled(True)
                    self.lbl_ollama_count.setText(t("hub_ollama_detected_count", count=len(models)))
                    self.lbl_ollama_count.setStyleSheet("color: #E2E8F0; font-size: 12px; font-weight: 600;")
                else:
                    self.combo_ollama_models.addItem(t("hub_ollama_no_models"))
                    self.combo_ollama_models.setEnabled(False)
                    self.btn_select_ollama.setEnabled(False)
                    self.lbl_ollama_count.setText(t("hub_ollama_no_models_hint"))
                    self.lbl_ollama_count.setStyleSheet("color: #94A3B8; font-size: 11px;")
                self.combo_ollama_models.blockSignals(False)
                return
        except Exception:
            pass

        self.lbl_ollama_status.setText(t("hub_ollama_status_disconnected", host=host))
        self.lbl_ollama_status.setStyleSheet("color: #71717A; font-size: 12px;")
        self.combo_ollama_models.blockSignals(True)
        self.combo_ollama_models.clear()
        self.combo_ollama_models.addItem(t("hub_ollama_disconnected_item"))
        self.combo_ollama_models.setToolTip(t("hub_ollama_disconnected_tip"))
        self.combo_ollama_models.setEnabled(False)
        self.btn_select_ollama.setEnabled(False)
        self.lbl_ollama_count.setText(t("hub_ollama_offline_hint"))
        self.lbl_ollama_count.setStyleSheet("color: #71717A; font-size: 11px;")
        self.combo_ollama_models.blockSignals(False)

    def _apply_selected_ollama(self):
        m_name = self.combo_ollama_models.currentData()
        if not m_name:
            return
        self.model_installed_signal.emit(f"ollama:{m_name}")
        self.lbl_ollama_feedback.setText(t("hub_ollama_selected_ok", name=m_name))
        self.lbl_ollama_feedback.setStyleSheet("color: #30D158; font-size: 12px; font-weight: bold; padding: 2px 0;")
        self.lbl_ollama_feedback.show()

    def _start_custom_hf_download(self):
        repo_id = self.txt_mt_repo.text().strip()
        if not repo_id:
            return
        folder_name = self.txt_mt_folder.text().strip() or repo_id.split("/")[-1]
        self._start_hf_download(repo_id, folder_name, "mt")

    def _start_ollama_pull(self):
        model_name = self.txt_ollama_name.text().strip()
        if not model_name or self.is_downloading:
            return
        self.is_downloading = True
        self.cancel_event.clear()
        self._set_status(t("hub_status_ollama_pulling", name=model_name), is_busy=True)

        def worker():
            success = pull_ollama_model(model_name)
            self.is_downloading = False
            if self.cancel_event.is_set():
                self._set_status(t("hub_status_cancelled"), is_busy=False)
            elif success:
                self._set_status(t("hub_status_ollama_ready", name=model_name), is_busy=False)
                self.model_installed_signal.emit(f"ollama:{model_name}")
                QTimer.singleShot(0, self._check_ollama_status)
            else:
                self._set_status(t("hub_status_ollama_failed"), is_busy=False)

        threading.Thread(target=worker, daemon=True).start()


def ModelDownloaderDialog(parent=None, category: str = "stt"):
    """Geriye dönük uyumluluk fabrikası: İstenen kategoriye göre doğru bağımsız pop-up'ı döner."""
    if str(category).lower() == "mt":
        return MTDownloaderDialog(parent)
    return STTDownloaderDialog(parent)
