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


class ModelDownloaderDialog(QDialog):
    """
    Kullanıcının kod yazmadan tek tıkla yeni modeller ekleyebileceği
    modern koyu temalı model yönetim penceresi.
    """
    model_installed_signal = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📥 Model Yöneticisi & İndirici (Model Hub)")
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
                background-color: {THEME_ACCENT_BLUE};
                color: #0f172a;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 12px;
            }}
            QPushButton#btnDownload:hover {{
                background-color: #7dd3fc;
            }}
            QPushButton#btnDisabled {{
                background-color: #334155;
                color: {THEME_ACCENT_GREEN};
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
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

        title = QLabel("📦 Model Hub — Tek Tıkla Model İndir & Bağla")
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {THEME_TEXT};")
        subtitle = QLabel("İndirilen tüm modeller anında Kontrol Masası açılır menüsüne eklenir.")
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

        for model in AVAILABLE_PRESET_MODELS:
            card = QFrame()
            card.setObjectName("cardItem")
            c_layout = QHBoxLayout(card)
            c_layout.setContentsMargins(8, 8, 8, 8)

            info_layout = QVBoxLayout()
            lbl_name = QLabel(f"<b>{model['name']}</b> ({model['size_str']})")
            lbl_name.setStyleSheet(f"color: {THEME_TEXT}; font-size: 13px;")
            lbl_desc = QLabel(model['description'])
            lbl_desc.setStyleSheet(f"color: {THEME_TEXT_MUTED}; font-size: 11px;")
            info_layout.addWidget(lbl_name)
            info_layout.addWidget(lbl_desc)

            c_layout.addLayout(info_layout, 1)

            is_installed = model['id'] in installed_models
            if is_installed:
                btn = QPushButton("✅ Kurulu")
                btn.setObjectName("btnDisabled")
                btn.setEnabled(False)
            else:
                btn = QPushButton("📥 İndir")
                btn.setObjectName("btnDownload")
                btn.clicked.connect(lambda _, m=model: self._start_hf_download(m['repo_id'], m['id'], m['category']))

            c_layout.addWidget(btn)
            scroll_layout.addWidget(card)

        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        preset_layout.addWidget(scroll)
        tabs.addTab(tab_presets, "⭐ Önerilenler")

        # 2. Sekme: Hugging Face'den Özel Model Ekle
        tab_custom = QWidget()
        custom_layout = QVBoxLayout(tab_custom)
        custom_layout.setContentsMargins(14, 14, 14, 14)
        custom_layout.setSpacing(10)

        lbl_custom_desc = QLabel("Hugging Face üzerindeki herhangi bir CTranslate2 veya ONNX modelini doğrudan indirin:")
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

        btn_custom_dl = QPushButton("📥 Modeli İndir ve Sisteme Ekle")
        btn_custom_dl.setObjectName("btnDownload")
        btn_custom_dl.setAccessibleName("Modeli İndir ve Ekle")
        btn_custom_dl.setAccessibleDescription("Belirtilen Hugging Face reposundaki modeli indirip sisteme kaydeder.")
        btn_custom_dl.clicked.connect(self._start_custom_hf_download)
        custom_layout.addWidget(btn_custom_dl)
        custom_layout.addStretch()
        tabs.addTab(tab_custom, "🌐 Hugging Face")

        # 3. Sekme: Ollama Modeli Çek
        tab_ollama = QWidget()
        ollama_layout = QVBoxLayout(tab_ollama)
        ollama_layout.setContentsMargins(14, 14, 14, 14)
        ollama_layout.setSpacing(10)

        lbl_ollama_desc = QLabel("Bilgisayarınızdaki yerel Ollama servisine yeni bir model çekin:")
        lbl_ollama_desc.setStyleSheet(f"color: {THEME_TEXT_MUTED}; font-size: 12px;")
        ollama_layout.addWidget(lbl_ollama_desc)

        self.txt_ollama_name = QLineEdit()
        self.txt_ollama_name.setPlaceholderText("Model Adı (örn: qwen2.5:3b, smollm2:1.7b, llama3.2)")
        self.txt_ollama_name.setAccessibleName("Ollama Model Adı")
        self.txt_ollama_name.setAccessibleDescription("Ollama kütüphanesinden çekilecek modelin adını ve etiketini girin.")
        ollama_layout.addWidget(self.txt_ollama_name)

        btn_ollama_dl = QPushButton("🦙 Ollama Modeli Çek (Pull)")
        btn_ollama_dl.setObjectName("btnDownload")
        btn_ollama_dl.setAccessibleName("Ollama Modeli Çek")
        btn_ollama_dl.setAccessibleDescription("Belirtilen modeli yerel Ollama sunucusuna indirir.")
        btn_ollama_dl.clicked.connect(self._start_ollama_pull)
        ollama_layout.addWidget(btn_ollama_dl)
        ollama_layout.addStretch()
        tabs.addTab(tab_ollama, "🦙 Ollama")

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

        self.btn_cancel = QPushButton("⏹ İndirmeyi İptal Et")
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

        def worker():
            success = download_hf_model(
                repo_id=repo_id,
                target_folder_name=folder_name,
                category=category,
                status_callback=lambda s: print(f"[ModelHub] {s}"),
                cancel_event=self.cancel_event
            )
            self.is_downloading = False
            if self.cancel_event.is_set():
                self._set_status("⚠️ İndirme kullanıcı tarafından iptal edildi.", is_busy=False)
            elif success:
                self._set_status(f"✅ {folder_name} başarıyla kuruldu!", is_busy=False)
                self.model_installed_signal.emit(folder_name)
            else:
                self._set_status(f"❌ İndirme başarısız oldu!", is_busy=False)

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
