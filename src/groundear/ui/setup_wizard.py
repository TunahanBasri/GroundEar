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
        self.setWindowTitle("GroundEar - Hoş Geldiniz")
        self.setFixedSize(520, 360)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        
        self.missing_packages: List[str] = []
        self.missing_models: List[str] = []
        
        self._init_ui()
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        lbl_header = QLabel("🚀 GroundEar Çalışmaya Hazır!")
        lbl_header.setStyleSheet("font-size: 19px; font-weight: bold; color: #ffffff;")
        lbl_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_header)
        
        lbl_desc = QLabel(
            "Sistem motoru ve kütüphaneler başarıyla hazırlandı. Çeviri yapabilmek için "
            "cihazınızda henüz bir ses tanıma (STT) veya çeviri modeli (MT) bulunmuyor.\n\n"
            "Dilerseniz önerilen modelleri şimdi tek tıkla indirebilir veya doğrudan uygulamayı "
            "başlatıp arayüzü ve ayarları keşfedebilirsiniz."
        )
        lbl_desc.setWordWrap(True)
        lbl_desc.setStyleSheet("font-size: 13px; color: #D1D1D6; line-height: 1.4;")
        layout.addWidget(lbl_desc)
        
        # Status Frame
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
        
        self.lbl_deps = QLabel("🔄 Sistem Gereksinimleri Kontrol Ediliyor...")
        self.lbl_deps.setStyleSheet("color: #FF9F0A; font-weight: bold; font-size: 12px;")
        s_layout.addWidget(self.lbl_deps)
        
        self.lbl_models = QLabel("🔄 Modeller Kontrol Ediliyor...")
        self.lbl_models.setStyleSheet("color: #FF9F0A; font-weight: bold; font-size: 12px;")
        s_layout.addWidget(self.lbl_models)
        
        layout.addWidget(status_frame)
        layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        # İkincil Buton: Modelleri Şimdi İndir
        self.btn_download = QPushButton("📥 Modelleri Şimdi İndir")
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
        self.btn_skip = QPushButton("🚀 Uygulamayı Başlat (Arayüzü Keşfet)")
        self.btn_skip.setStyleSheet("""
            QPushButton {
                background-color: #0A84FF; color: white; border: none; 
                border-radius: 8px; padding: 10px 16px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: #0071E3; }
        """)
        self.btn_skip.clicked.connect(self.accept)
        
        btn_layout.addWidget(self.btn_download)
        btn_layout.addWidget(self.btn_skip)
        
        layout.addLayout(btn_layout)
        self.setStyleSheet("QDialog { background-color: #141416; color: #ffffff; }")
        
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
            self.missing_models.append("Çeviri Modeli (MT)")
            
        if self.missing_packages:
            self.lbl_deps.setText(f"⚠️ Eksik Paketler: {', '.join(self.missing_packages)}")
            self.lbl_deps.setStyleSheet("color: #FF9F0A; font-weight: bold; font-size: 12px;")
        else:
            self.lbl_deps.setText("✅ Sistem Motoru & Kütüphaneler: Hazır")
            self.lbl_deps.setStyleSheet("color: #30D158; font-weight: bold; font-size: 12px;")
            
        if self.missing_models:
            self.lbl_models.setText("ℹ️ AI Modelleri: Henüz indirilmedi (Arayüzden sonradan eklenebilir)")
            self.lbl_models.setStyleSheet("color: #0A84FF; font-weight: 500; font-size: 12px;")
        else:
            self.lbl_models.setText("✅ AI Modelleri: Kurulu ve Hazır")
            self.lbl_models.setStyleSheet("color: #30D158; font-weight: bold; font-size: 12px;")
            
        if self.missing_packages or self.missing_models:
            self.btn_download.setEnabled(True)
            return False # Sihirbazı göster
        
        self.accept() # Her şey kuruluysa doğrudan geç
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
