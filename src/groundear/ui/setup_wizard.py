import sys
import importlib.util
from typing import List, Dict

try:
    from PySide6.QtCore import Qt, QSize
    from PySide6.QtWidgets import (
        QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
        QPushButton, QProgressBar, QFrame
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
    class Qt:
        WindowType = type('WindowType', (), {'Dialog': 1, 'CustomizeWindowHint': 2, 'WindowTitleHint': 4})
        AlignmentFlag = type('AlignmentFlag', (), {'AlignCenter': 1})

class SetupWizardDialog(QDialog):
    """
    İlk çalıştırmada bağımlılıkları ve modelleri denetleyen, 
    eksikse kullanıcıdan onay alarak Kurulum Sihirbazı'nı gösteren sınıf.
    """
    def __init__(self, parent=None, config=None):
        super().__init__(parent)
        self.config = config or {}
        self.setWindowTitle("GroundEar - İlk Kurulum Sihirbazı")
        self.setFixedSize(500, 350)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        
        self.missing_packages: List[str] = []
        self.missing_models: List[str] = []
        
        self._init_ui()
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        lbl_header = QLabel("🚀 GroundEar'e Hoş Geldiniz!")
        lbl_header.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        lbl_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_header)
        
        lbl_desc = QLabel("Uygulamanın çevrimdışı çalışabilmesi için gerekli AI modellerinin ve kütüphanelerin cihazınızda kurulu olması gerekmektedir.")
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet("font-size: 13px; color: #c8d6e5;")
        layout.addWidget(lbl_desc)
        
        # Status Frame
        status_frame = QFrame()
        status_frame.setStyleSheet("""
            QFrame {
                background-color: #2c2c2e;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 10px;
                padding: 10px;
            }
        """)
        s_layout = QVBoxLayout(status_frame)
        
        self.lbl_deps = QLabel("🔄 Sistem Gereksinimleri Kontrol Ediliyor...")
        self.lbl_deps.setStyleSheet("color: #FF9F0A; font-weight: bold;")
        s_layout.addWidget(self.lbl_deps)
        
        self.lbl_models = QLabel("🔄 Modeller Kontrol Ediliyor...")
        self.lbl_models.setStyleSheet("color: #FF9F0A; font-weight: bold;")
        s_layout.addWidget(self.lbl_models)
        
        layout.addWidget(status_frame)
        layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.btn_download = QPushButton("📥 İndiriciyi Aç ve Eksikleri Gider")
        self.btn_download.setStyleSheet("""
            QPushButton {
                background-color: #0A84FF; color: white; border: none; 
                border-radius: 8px; padding: 10px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: #0071E3; }
            QPushButton:disabled { background-color: rgba(255, 255, 255, 0.1); color: #8E8E93; }
        """)
        self.btn_download.clicked.connect(self._open_downloader)
        self.btn_download.setEnabled(False)
        
        self.btn_skip = QPushButton("Devam Et (Zaten Kurulu)")
        self.btn_skip.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.12); color: white; border: none; 
                border-radius: 8px; padding: 10px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 0.2); }
        """)
        self.btn_skip.clicked.connect(self.accept)
        
        btn_layout.addWidget(self.btn_skip)
        btn_layout.addWidget(self.btn_download)
        
        layout.addLayout(btn_layout)
        self.setStyleSheet("QDialog { background-color: #1c1c1e; color: #ffffff; }")
        
    def check_system(self):
        """Eksikleri tarar, gerekirse butonu aktifleştirir."""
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
            self.missing_models.append("Çeviri Modeli (MT)")
            
        if self.missing_packages:
            self.lbl_deps.setText(f"❌ Eksik Kütüphaneler: {', '.join(self.missing_packages)}")
            self.lbl_deps.setStyleSheet("color: #e74c3c; font-weight: bold;")
        else:
            self.lbl_deps.setText("✅ Kütüphaneler Tamam")
            self.lbl_deps.setStyleSheet("color: #4fae63; font-weight: bold;")
            
        if self.missing_models:
            self.lbl_models.setText(f"❌ Eksik Modeller: {', '.join(self.missing_models)}")
            self.lbl_models.setStyleSheet("color: #e74c3c; font-weight: bold;")
        else:
            self.lbl_models.setText("✅ Önerilen Modeller Kurulu")
            self.lbl_models.setStyleSheet("color: #4fae63; font-weight: bold;")
            
        if self.missing_packages or self.missing_models:
            self.btn_download.setEnabled(True)
            return False # Needs setup
        
        self.accept() # Auto skip if everything is fine
        return True

    def _open_downloader(self):
        try:
            from groundear.ui.model_downloader import ModelDownloaderDialog
            dlg = ModelDownloaderDialog(self)
            dlg.exec()
            # After downloader is closed, check again
            self.missing_packages.clear()
            self.missing_models.clear()
            self.check_system()
        except Exception as e:
            self.lbl_deps.setText(f"İndirici açılamadı: {e}")
