import sys
import importlib.util
from typing import List, Dict

try:
    from PySide6.QtCore import Qt, QSize, QSettings
    from PySide6.QtWidgets import (
        QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
        QPushButton, QProgressBar, QFrame, QComboBox, QCheckBox
    )
    from PySide6.QtGui import QFont, QIcon
    HAS_GUI = True
except ImportError:
    HAS_GUI = False
    class QDialog:
        def __init__(self, *args, **kwargs): pass
        def exec(self): return 0
        def accept(self): pass
        def setWindowTitle(self, *args): pass
        def setFixedSize(self, *args): pass
        def setWindowFlags(self, *args): pass
    class QComboBox:
        def __init__(self, *args, **kwargs): pass
    class Qt:
        WindowType = type('WindowType', (), {'Dialog': 1, 'CustomizeWindowHint': 2, 'WindowTitleHint': 4})
        AlignmentFlag = type('AlignmentFlag', (), {'AlignCenter': 1, 'AlignRight': 2})

from groundear.ui.i18n import t, set_ui_language, get_ui_language, SUPPORTED_UI_LANGUAGES


class SetupWizardDialog(QDialog):
    """
    İlk çalıştırmada bağımlılıkları ve modelleri denetleyen, 
    kullanıcıya akıllı küresel dille (EN/TR) rehberlik eden modern karşılama penceresi.
    """
    def __init__(self, parent=None, config=None):
        super().__init__(parent)
        self.config = config or {}
        self.setWindowTitle(t("wizard_title"))
        self.setFixedSize(540, 420)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        
        self.missing_packages: List[str] = []
        self.missing_models: List[str] = []
        
        self._init_ui()
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 16, 20, 20)

        # ── 1. Üst Çubuk (Brand & Dil Seçici) ─────────────────────────
        top_bar = QHBoxLayout()
        lbl_brand = QLabel("GroundEar")
        lbl_brand.setStyleSheet("font-size: 13px; font-weight: bold; color: #8E8E93;")
        top_bar.addWidget(lbl_brand)
        top_bar.addStretch()

        self.combo_lang = QComboBox()
        self.combo_lang.setStyleSheet("""
            QComboBox {
                background-color: #242429;
                color: #EDEDED;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 6px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: 500;
            }
            QComboBox::drop-down { border: none; width: 14px; }
            QComboBox QAbstractItemView {
                background-color: #1E1E22;
                color: #FAFAFA;
                selection-background-color: #2F2F36;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 6px;
                padding: 2px;
            }
        """)
        for code, label in SUPPORTED_UI_LANGUAGES.items():
            self.combo_lang.addItem(label, code)

        cur_lang = get_ui_language()
        for i in range(self.combo_lang.count()):
            if self.combo_lang.itemData(i) == cur_lang:
                self.combo_lang.setCurrentIndex(i)
                break
        self.combo_lang.currentIndexChanged.connect(self._on_lang_changed)
        top_bar.addWidget(self.combo_lang)
        layout.addLayout(top_bar)
        
        # ── 2. Başlık ve Açıklama ─────────────────────────────────────
        self.lbl_header = QLabel(t("wizard_ready_header"))
        self.lbl_header.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        self.lbl_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_header)
        
        self.lbl_desc = QLabel(t("wizard_desc"))
        self.lbl_desc.setWordWrap(True)
        self.lbl_desc.setStyleSheet("font-size: 13px; color: #D1D1D6; line-height: 1.4;")
        layout.addWidget(self.lbl_desc)
        
        # ── 3. Durum Paneli ───────────────────────────────────────────
        status_frame = QFrame()
        status_frame.setStyleSheet("""
            QFrame {
                background-color: #242429;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 10px;
                padding: 12px;
            }
        """)
        s_layout = QVBoxLayout(status_frame)
        s_layout.setSpacing(6)
        
        self.lbl_deps = QLabel(t("wizard_status_deps_ok"))
        self.lbl_deps.setStyleSheet("color: #30D158; font-weight: bold; font-size: 12px;")
        s_layout.addWidget(self.lbl_deps)
        
        self.lbl_models = QLabel(t("wizard_status_no_models"))
        self.lbl_models.setStyleSheet("color: #0A84FF; font-weight: 500; font-size: 12px;")
        s_layout.addWidget(self.lbl_models)
        
        layout.addWidget(status_frame)
        layout.addStretch()

        # ── 4. Bir Daha Gösterme Onay Kutusu ─────────────────────────
        self.chk_dont_show = QCheckBox(t("wizard_dont_show_again"))
        self.chk_dont_show.setStyleSheet("""
            QCheckBox {
                color: #8E8E93;
                font-size: 11px;
                spacing: 6px;
            }
            QCheckBox:hover {
                color: #FFFFFF;
            }
        """)
        layout.addWidget(self.chk_dont_show, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # ── 5. Eylem Butonları ────────────────────────────────────────
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        # İkincil Buton: Modelleri Şimdi İndir
        self.btn_download = QPushButton(t("wizard_btn_download"))
        self.btn_download.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.08); color: #E4E4E7; border: 1px solid rgba(255, 255, 255, 0.12); 
                border-radius: 8px; padding: 10px 14px; font-weight: 600; font-size: 12px;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 0.16); color: #FFFFFF; }
            QPushButton:disabled { background-color: rgba(255, 255, 255, 0.04); color: #636366; }
        """)
        self.btn_download.clicked.connect(self._open_downloader)
        
        # Birincil Buton: Uygulamayı Başlat (Arayüzü Keşfet)
        self.btn_skip = QPushButton(t("wizard_btn_explore"))
        self.btn_skip.setStyleSheet("""
            QPushButton {
                background-color: #0A84FF; color: white; border: none; 
                border-radius: 8px; padding: 10px 16px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: #0071E3; }
        """)
        self.btn_skip.clicked.connect(self._on_explore_clicked)
        
        btn_layout.addWidget(self.btn_download)
        btn_layout.addWidget(self.btn_skip)
        
        layout.addLayout(btn_layout)
        self.setStyleSheet("QDialog { background-color: #141416; color: #ffffff; }")

    def _on_explore_clicked(self):
        if hasattr(self, "chk_dont_show") and self.chk_dont_show.isChecked():
            try:
                settings = QSettings("GroundEar", "GroundEar")
                settings.setValue("skip_setup_wizard", True)
            except Exception:
                pass
        self.accept()

    def _on_lang_changed(self, idx: int):
        lang_code = self.combo_lang.itemData(idx)
        if lang_code:
            set_ui_language(lang_code)
            self._update_ui_texts()

    def _update_ui_texts(self):
        self.setWindowTitle(t("wizard_title"))
        self.lbl_header.setText(t("wizard_ready_header"))
        self.lbl_desc.setText(t("wizard_desc"))
        self.btn_download.setText(t("wizard_btn_download"))
        self.btn_skip.setText(t("wizard_btn_explore"))
        if hasattr(self, "chk_dont_show"):
            self.chk_dont_show.setText(t("wizard_dont_show_again"))
        if self.missing_packages:
            self.lbl_deps.setText(t("wizard_status_deps_missing", pkgs=", ".join(self.missing_packages)))
            self.lbl_deps.setStyleSheet("color: #FF9F0A; font-weight: bold; font-size: 12px;")
        else:
            self.lbl_deps.setText(t("wizard_status_deps_ok"))
            self.lbl_deps.setStyleSheet("color: #30D158; font-weight: bold; font-size: 12px;")

        if self.missing_models:
            self.lbl_models.setText(t("wizard_status_no_models"))
            self.lbl_models.setStyleSheet("color: #0A84FF; font-weight: 500; font-size: 12px;")
        else:
            self.lbl_models.setText(t("wizard_status_models_ok"))
            self.lbl_models.setStyleSheet("color: #30D158; font-weight: bold; font-size: 12px;")
        
    def check_system(self):
        """Eksikleri tarar, sakin ve açıklayıcı durum gösterir."""
        # 1. Paketler
        for pkg in ["ctranslate2", "transformers", "sentencepiece", "sherpa_onnx"]:
            if importlib.util.find_spec(pkg) is None:
                self.missing_packages.append(pkg)
                
        # 2. Modeller (Varsayılanlar)
        from groundear.core.model_manager import get_model_path
        stt_dir = get_model_path("stt", "sensevoice")
        if not ((stt_dir / "model.int8.onnx").is_file()):
            self.missing_models.append("SenseVoice (STT)")
            
        mt_dir = get_model_path("mt", self.config.get("translation", {}).get("engine", "nllb_ct2_1.3b"))
        if not (mt_dir / "model.bin").is_file():
            self.missing_models.append("Neural MT Model")
            
        if self.missing_packages:
            self.lbl_deps.setText(t("wizard_status_deps_missing", pkgs=", ".join(self.missing_packages)))
            self.lbl_deps.setStyleSheet("color: #FF9F0A; font-weight: bold; font-size: 12px;")
        else:
            self.lbl_deps.setText(t("wizard_status_deps_ok"))
            self.lbl_deps.setStyleSheet("color: #30D158; font-weight: bold; font-size: 12px;")
            
        if self.missing_models:
            self.lbl_models.setText(t("wizard_status_no_models"))
            self.lbl_models.setStyleSheet("color: #0A84FF; font-weight: 500; font-size: 12px;")
        else:
            self.lbl_models.setText(t("wizard_status_models_ok"))
            self.lbl_models.setStyleSheet("color: #30D158; font-weight: bold; font-size: 12px;")
            
        if self.missing_packages or self.missing_models:
            self.btn_download.setEnabled(True)
            return False # Sihirbazı göster
        
        self.accept() # Her şey kuruluysa doğrudan geç
        return True

    def _open_downloader(self):
        try:
            from groundear.ui.model_downloader import STTDownloaderDialog, MTDownloaderDialog
            # 1. Adım: Ses Tanıma (STT) 1x3 Penceresi
            dlg_stt = STTDownloaderDialog(self)
            dlg_stt.exec()
            # 2. Adım: Çeviri (MT) 1x4 Penceresi
            dlg_mt = MTDownloaderDialog(self)
            dlg_mt.exec()
            # Kapatıldıktan sonra sistem durumunu yeniden kontrol et
            self.missing_packages.clear()
            self.missing_models.clear()
            self.check_system()
        except Exception as e:
            self.lbl_deps.setText(f"Error opening downloader: {e}")
