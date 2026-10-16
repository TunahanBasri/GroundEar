"""
GroundEar :: Model İndirici ve Yönetici Diyaloğu (ModelDownloaderDialog)
=============================================================================
Arayüzden tek tıkla model indirme, Hugging Face reposu bağlama veya
Ollama dil modellerini sisteme çekme imkanı sunar.
"""

import sys
import threading
from pathlib import Path
from typing import Optional

try:
    from PySide6.QtCore import Qt, Signal, QTimer
    from PySide6.QtWidgets import (
        QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
        QPushButton, QLineEdit, QProgressBar, QTabWidget,
        QScrollArea, QFrame, QMessageBox
    )
    from PySide6.QtGui import QColor, QFont
    HAS_GUI = True
except ImportError:
    HAS_GUI = False
    class QDialog:
        def __init__(self, *args, **kwargs): pass

from groundear.core.model_manager import (
    AVAILABLE_PRESET_MODELS,
    get_installed_local_models,
    get_installed_ollama_models,
    download_hf_model,
    pull_ollama_model
)

from .theme import (
    THEME_BG, THEME_SURFACE, THEME_ELEVATED, THEME_ACCENT_BLUE,
    THEME_ACCENT_GREEN, THEME_TEXT, THEME_TEXT_MUTED
)
from groundear.ui.i18n import t


class ModelDownloaderDialog(QDialog):
    """
    Kullanıcının kod yazmadan tek tıkla yeni modeller ekleyebileceği
    modern koyu temalı model yönetim penceresi.
    """
    model_installed_signal = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("hub_title"))
        self.resize(540, 500)
        self.is_downloading = False
        self.cancel_event = threading.Event()

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {THEME_BG};
                color: {THEME_TEXT};
                font-family: 'Segoe UI', 'Roboto', sans-serif;
            }}
            QTabWidget::pane {{
                border: 1px solid #334155;
                background-color: {THEME_SURFACE};
                border-radius: 8px;
            }}
            QTabBar::tab {{
                background: {THEME_BG};
                color: {THEME_TEXT_MUTED};
                padding: 8px 16px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: 500;
            }}
            QTabBar::tab:selected {{
                background: {THEME_SURFACE};
                color: {THEME_ACCENT_BLUE};
                font-weight: bold;
            }}
            QFrame#cardItem {{
                background-color: {THEME_SURFACE};
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 10px;
            }}
            QLineEdit {{
                background-color: {THEME_ELEVATED};
                border: 1px solid #475569;
                border-radius: 6px;
                padding: 8px 12px;
                color: {THEME_TEXT};
                font-size: 13px;
            }}
            QPushButton#btnDownload {{
                background-color: #0A84FF;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: bold;
                font-size: 12px;
            }}
            QPushButton#btnDownload:hover {{
                background-color: #0071E3;
                color: #FFFFFF;
            }}
            QPushButton#btnDownload:pressed {{
                background-color: #005BB5;
                color: #FFFFFF;
            }}
            QPushButton#btnDisabled {{
                background-color: rgba(48, 209, 88, 0.15);
                color: #30D158;
                border: 1px solid rgba(48, 209, 88, 0.35);
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: bold;
                font-size: 12px;
            }}
            QProgressBar {{
                background-color: {THEME_ELEVATED};
                border-radius: 4px;
                height: 8px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: {THEME_ACCENT_GREEN};
                border-radius: 4px;
            }}
            QPushButton:focus, QLineEdit:focus, QScrollArea:focus, QTabWidget:focus {{
                border: 2px solid #38BDF8;
                outline: none;
            }}
        """)

        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(12)

        title = QLabel(t("hub_title"))
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {THEME_TEXT};")
        subtitle = QLabel(t("hub_subtitle"))
        subtitle.setStyleSheet(f"font-size: 12px; color: {THEME_TEXT_MUTED};")
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Sekmeli Yapı
        tabs = QTabWidget()

        # 1. Sekme: Önerilen Hazır Modeller
        tab_presets = QWidget()
        preset_layout = QVBoxLayout(tab_presets)
        preset_layout.setContentsMargins(10, 10, 10, 10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(8)

        installed_models = get_installed_local_models().get("mt", []) + get_installed_local_models().get("stt", [])

        def create_section_header(title_text, subtitle_text):
            sec_widget = QWidget()
            sec_layout = QVBoxLayout(sec_widget)
            sec_layout.setContentsMargins(4, 12, 4, 4)
            sec_layout.setSpacing(2)
            lbl_title = QLabel(title_text)
            lbl_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #38BDF8;")
            lbl_sub = QLabel(subtitle_text)
            lbl_sub.setStyleSheet(f"font-size: 11px; color: {THEME_TEXT_MUTED};")
            sec_layout.addWidget(lbl_title)
            sec_layout.addWidget(lbl_sub)
            return sec_widget

        def create_model_card(model):
            card = QFrame()
            card.setObjectName("cardItem")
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
                f"<span style='color: {THEME_TEXT_MUTED};'>({model['size_str']})</span>"
            )
            lbl_name.setStyleSheet(f"color: {THEME_TEXT}; font-size: 13px;")
            lbl_desc = QLabel(model['description'])
            lbl_desc.setStyleSheet(f"color: {THEME_TEXT_MUTED}; font-size: 11px;")
            lbl_desc.setWordWrap(True)
            info_layout.addWidget(lbl_name)
            info_layout.addWidget(lbl_desc)

            c_layout.addLayout(info_layout, 1)

            is_installed = model['id'] in installed_models
            if is_installed:
                btn = QPushButton(t("btn_installed"))
                btn.setObjectName("btnDisabled")
                btn.setEnabled(False)
            else:
                btn = QPushButton(t("btn_download"))
                btn.setObjectName("btnDownload")
                btn.clicked.connect(lambda _, m=model: self._start_hf_download(m['repo_id'], m['id'], m['category']))

            c_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignVCenter)
            return card

        # 🎙️ STT (Ses Tanıma) Bölümü
        scroll_layout.addWidget(create_section_header(t("hub_section_stt"), t("hub_section_stt_desc")))
        for model in AVAILABLE_PRESET_MODELS:
            if model.get("category") == "stt":
                scroll_layout.addWidget(create_model_card(model))

        # 🧠 MT (Çeviri) Bölümü
        scroll_layout.addWidget(create_section_header(t("hub_section_mt"), t("hub_section_mt_desc")))
        for model in AVAILABLE_PRESET_MODELS:
            if model.get("category") == "mt":
                scroll_layout.addWidget(create_model_card(model))

        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        preset_layout.addWidget(scroll)
        tabs.addTab(tab_presets, t("hub_tab_presets"))

        # 2. Sekme: Hugging Face'den Özel Model Ekle
        tab_custom = QWidget()
        custom_layout = QVBoxLayout(tab_custom)
        custom_layout.setContentsMargins(14, 14, 14, 14)
        custom_layout.setSpacing(10)

        lbl_custom_desc = QLabel(t("hub_custom_hf_desc"))
        lbl_custom_desc.setStyleSheet(f"color: {THEME_TEXT_MUTED}; font-size: 12px;")
        custom_layout.addWidget(lbl_custom_desc)

        self.txt_hf_repo = QLineEdit()
        self.txt_hf_repo.setPlaceholderText("Repo ID (örn: OpenNMT/nllb-200-distilled-1.3B-ct2-int8)")
        self.txt_hf_repo.setAccessibleName("Hugging Face Repo Kimliği")
        self.txt_hf_repo.setAccessibleDescription("Hugging Face platformundaki CTranslate2 veya ONNX modelinin repo yolunu girin.")
        custom_layout.addWidget(self.txt_hf_repo)

        self.txt_folder_name = QLineEdit()
        self.txt_folder_name.setPlaceholderText("Klasör Adı (İsteğe bağlı, örn: cevirenmodel2.7b)")
        self.txt_folder_name.setAccessibleName("Yerel Klasör Adı")
        self.txt_folder_name.setAccessibleDescription("Modelin bilgisayarınızda saklanacağı hedef klasör adı.")
        custom_layout.addWidget(self.txt_folder_name)

        btn_custom_dl = QPushButton(t("hub_custom_hf_btn"))
        btn_custom_dl.setObjectName("btnDownload")
        btn_custom_dl.setAccessibleName("Modeli İndir ve Ekle")
        btn_custom_dl.setAccessibleDescription("Belirtilen Hugging Face reposundaki modeli indirip sisteme kaydeder.")
        btn_custom_dl.clicked.connect(self._start_custom_hf_download)
        custom_layout.addWidget(btn_custom_dl)
        custom_layout.addStretch()
        tabs.addTab(tab_custom, t("hub_tab_hf"))

        # 3. Sekme: Ollama Modeli Çek
        tab_ollama = QWidget()
        ollama_layout = QVBoxLayout(tab_ollama)
        ollama_layout.setContentsMargins(14, 14, 14, 14)
        ollama_layout.setSpacing(10)

        lbl_ollama_desc = QLabel(t("hub_ollama_desc"))
        lbl_ollama_desc.setStyleSheet(f"color: {THEME_TEXT_MUTED}; font-size: 12px;")
        ollama_layout.addWidget(lbl_ollama_desc)

        self.txt_ollama_name = QLineEdit()
        self.txt_ollama_name.setPlaceholderText("Model Adı (örn: qwen2.5:3b, smollm2:1.7b, llama3.2)")
        self.txt_ollama_name.setAccessibleName("Ollama Model Adı")
        self.txt_ollama_name.setAccessibleDescription("Ollama kütüphanesinden çekilecek modelin adını ve etiketini girin.")
        ollama_layout.addWidget(self.txt_ollama_name)

        btn_ollama_dl = QPushButton(t("hub_ollama_btn"))
        btn_ollama_dl.setObjectName("btnDownload")
        btn_ollama_dl.setAccessibleName("Ollama Modeli Çek")
        btn_ollama_dl.setAccessibleDescription("Belirtilen modeli yerel Ollama sunucusuna indirir.")
        btn_ollama_dl.clicked.connect(self._start_ollama_pull)
        ollama_layout.addWidget(btn_ollama_dl)
        ollama_layout.addStretch()
        tabs.addTab(tab_ollama, t("hub_tab_ollama"))

        main_layout.addWidget(tabs)

        # İlerleme Çubuğu ve Durum
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Sonsuz döngü / busy bar
        self.progress_bar.hide()
        main_layout.addWidget(self.progress_bar)

        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet(f"color: {THEME_ACCENT_GREEN}; font-size: 12px; font-weight: bold;")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.lbl_status)

        self.btn_cancel = QPushButton(t("btn_cancel_dl"))
        self.btn_cancel.setObjectName("btnCancel")
        self.btn_cancel.setStyleSheet("""
            QPushButton#btnCancel {
                background-color: #242429;
                color: #EF4444;
                border: 1px solid #7F1D1D;
                border-radius: 6px;
                padding: 6px 16px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton#btnCancel:hover {
                background-color: #7F1D1D;
                color: #FFFFFF;
            }
        """)
        self.btn_cancel.hide()
        self.btn_cancel.clicked.connect(self._cancel_download)
        main_layout.addWidget(self.btn_cancel, alignment=Qt.AlignmentFlag.AlignCenter)

    def _cancel_download(self):
        self.cancel_event.set()
        self.btn_cancel.setEnabled(False)
        self.lbl_status.setText("⚠️ İndirme iptal ediliyor...")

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
        self._set_status(f"İndiriliyor: {folder_name} (Hugging Face)...", is_busy=True)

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
                self._set_status("⚠️ İndirme kullanıcı tarafından iptal edildi.", is_busy=False)
            elif success:
                self._set_status(f"✅ {folder_name} başarıyla kuruldu!", is_busy=False)
                self.model_installed_signal.emit(folder_name)
            else:
                err_text = f": {last_error[-1][:80]}" if last_error else ""
                self._set_status(f"❌ İndirme başarısız oldu{err_text}", is_busy=False)

        threading.Thread(target=worker, daemon=True).start()

    def _start_custom_hf_download(self):
        repo_id = self.txt_hf_repo.text().strip()
        if not repo_id:
            return
        folder_name = self.txt_folder_name.text().strip() or repo_id.split("/")[-1]
        self._start_hf_download(repo_id, folder_name, "mt")

    def _start_ollama_pull(self):
        model_name = self.txt_ollama_name.text().strip()
        if not model_name or self.is_downloading:
            return
        self.is_downloading = True
        self.cancel_event.clear()
        self._set_status(f"Ollama modeli indiriliyor: {model_name}...", is_busy=True)

        def worker():
            success = pull_ollama_model(model_name)
            self.is_downloading = False
            if self.cancel_event.is_set():
                self._set_status("⚠️ İndirme kullanıcı tarafından iptal edildi.", is_busy=False)
            elif success:
                self._set_status(f"✅ Ollama modeli hazır: {model_name}!", is_busy=False)
                self.model_installed_signal.emit(f"ollama:{model_name}")
            else:
                self._set_status(f"❌ Ollama modeli çekilemedi (Ollama açık mı?)", is_busy=False)

        threading.Thread(target=worker, daemon=True).start()
