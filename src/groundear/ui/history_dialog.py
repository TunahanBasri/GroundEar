"""
GroundEar :: RAM-Only Güvenli Altyazı Geçmişi ve SRT / TXT Dışa Aktarma Penceresi
=============================================================================
%100 Gizlilik & Güvenlik Protokolü:
- Canlı çeviriler yalnızca geçici sistem belleğinde (RAM deque) tutulur.
- Arka planda asla diske otomatik günlük veya metin yazılmaz.
- Kullanıcı dilediğinde tek tıkla standart zaman kodlu SRT veya TXT olarak kaydedebilir.
- Program kapandığında bellek anında buharlaşır (wiped).
"""

import time
from typing import List, Dict, Any, Optional

try:
    from PySide6.QtWidgets import (
        QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
        QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog, QMessageBox, QFrame
    )
    from PySide6.QtCore import Qt
    HAS_GUI = True
except ImportError:
    HAS_GUI = False
    class QDialog:
        def __init__(self, *args, **kwargs): pass
    class Qt:
        AlignmentFlag = type('AlignmentFlag', (), {'AlignCenter': 1})


def format_srt_timestamp(seconds: float) -> str:
    """Saniye cinsinden süreyi standart SRT zaman biçimine çevirir (00:01:23,456)."""
    if seconds < 0:
        seconds = 0.0
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    if millis >= 1000:
        millis = 999
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


from collections import deque

class SubtitleHistoryManager:
    """Yalnızca RAM üzerinde çalışan hafif ve döner altyazı tamponu."""

    def __init__(self, max_items: int = 1500):
        self.max_items = max_items
        self.entries = deque(maxlen=max_items)
        self._session_start: Optional[float] = None

    def start_session(self):
        """Yeni bir altyazı oturumu başlatır ve zamanı sıfırlar."""
        self._session_start = time.time()

    def add_entry(self, source_text: str, target_text: str, duration_sec: float = 2.5):
        if not target_text and not source_text:
            return
        now = time.time()
        if self._session_start is None:
            self._session_start = now - duration_sec

        rel_start = max(0.0, now - self._session_start - duration_sec)
        # Önceki altyazıyla zaman çakışmasını engelle
        if len(self.entries) > 0:
            last_end = self.entries[-1]["end"]
            if rel_start < last_end:
                rel_start = last_end + 0.05

        calc_dur = max(1.2, float(duration_sec))
        rel_end = rel_start + calc_dur

        entry = {
            "start": rel_start,
            "end": rel_end,
            "source": source_text.strip(),
            "target": target_text.strip(),
            "timestamp": time.strftime("%H:%M:%S")
        }
        self.entries.append(entry)

    def clear(self):
        self.entries.clear()
        self._session_start = time.time()

    def get_all(self) -> List[Dict[str, Any]]:
        return list(self.entries)


from .theme import (
    THEME_BG, THEME_SURFACE, THEME_ELEVATED, THEME_ACCENT_BLUE,
    THEME_ACCENT_RED, THEME_TEXT, THEME_TEXT_MUTED, THEME_BORDER_SOLID
)


class SubtitleHistoryDialog(QDialog):
    """Kullanıcının RAM'deki çevirileri inceleyip SRT / TXT olarak dışa aktarabileceği modern pencere."""

    def __init__(self, history_manager: SubtitleHistoryManager, parent=None):
        super().__init__(parent)
        self.history = history_manager

        self.setWindowTitle("💾 Altyazı Oturumu Geçmişi & Dışa Aktar")
        self.resize(750, 480)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {THEME_BG};
                color: {THEME_TEXT};
                font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Roboto, sans-serif;
            }}
            QFrame#card {{
                background-color: {THEME_SURFACE};
                border-radius: 10px;
                padding: 10px;
            }}
            QTableWidget {{
                background-color: {THEME_SURFACE};
                color: {THEME_TEXT};
                border: 1px solid {THEME_BORDER_SOLID};
                border-radius: 8px;
                gridline-color: {THEME_ELEVATED};
                selection-background-color: {THEME_ACCENT_BLUE};
            }}
            QHeaderView::section {{
                background-color: {THEME_ELEVATED};
                color: {THEME_TEXT_MUTED};
                padding: 6px;
                font-weight: bold;
                border: none;
                border-bottom: 1px solid {THEME_BORDER_SOLID};
            }}
            QPushButton#actionBtn {{
                background-color: {THEME_ACCENT_BLUE};
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton#actionBtn:hover {{
                background-color: #0071E3;
            }}
            QPushButton#clearBtn {{
                background-color: {THEME_ELEVATED};
                color: {THEME_ACCENT_RED};
                border: none;
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: bold;
            }}
            QPushButton#clearBtn:hover {{
                background-color: rgba(255, 69, 58, 0.2);
            }}
            QPushButton#closeBtn {{
                background-color: transparent;
                color: {THEME_TEXT_MUTED};
                border: 1px solid {THEME_BORDER_SOLID};
                border-radius: 8px;
                padding: 8px 14px;
            }}
            QPushButton#closeBtn:hover {{
                background-color: {THEME_SURFACE};
            }}
            QPushButton:focus, QTableWidget:focus {{
                border: 2px solid #3B82F6;
                outline: none;
            }}
        """)

        self._init_ui()
        self._populate_table()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Üst Bilgi Kartı
        header_card = QFrame()
        header_card.setObjectName("card")
        h_box = QHBoxLayout(header_card)
        h_box.setContentsMargins(10, 8, 10, 8)

        lbl_info = QLabel("🔒 <b>Güvenlik & Gizlilik:</b> Bu oturumdaki çeviriler yalnızca RAM belleğinde tutulur. Program kapandığında sıfırlanır.")
        lbl_info.setStyleSheet("color: #4cd137; font-size: 12px;")
        h_box.addWidget(lbl_info)

        layout.addWidget(header_card)

        # Tablo
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Zaman", "Orijinal Konuşma", "Çevrilen Altyazı"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setAccessibleName("Altyazı Geçmişi Tablosu")
        self.table.setAccessibleDescription("Geçerli oturumdaki zaman damgaları, orijinal konuşmalar ve çeviriler listesi.")
        layout.addWidget(self.table)

        # Alt Butonlar
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_export_srt = QPushButton("🎬 SRT Olarak Kaydet")
        self.btn_export_srt.setObjectName("actionBtn")
        self.btn_export_srt.setAccessibleName("Altyazıları SRT Olarak Kaydet")
        self.btn_export_srt.setAccessibleDescription("Mevcut oturumdaki altyazıları standart zaman kodlu SRT dosyası olarak dışa aktarır.")
        self.btn_export_srt.clicked.connect(self._export_srt)

        self.btn_export_txt = QPushButton("📄 Düz Metin (TXT) Kaydet")
        self.btn_export_txt.setObjectName("actionBtn")
        self.btn_export_txt.setStyleSheet("background-color: #2b394a;")
        self.btn_export_txt.setAccessibleName("Altyazıları Düz Metin Olarak Kaydet")
        self.btn_export_txt.setAccessibleDescription("Mevcut oturumdaki altyazıları metin dosyası olarak dışa aktarır.")
        self.btn_export_txt.clicked.connect(self._export_txt)

        self.btn_clear = QPushButton("🗑️ Belleği Temizle")
        self.btn_clear.setObjectName("clearBtn")
        self.btn_clear.setAccessibleName("Oturum Belleğini Temizle")
        self.btn_clear.setAccessibleDescription("RAM belleğindeki tüm altyazı geçmişini temizler.")
        self.btn_clear.clicked.connect(self._clear_history)

        self.btn_close = QPushButton("Kapat")
        self.btn_close.setObjectName("closeBtn")
        self.btn_close.setAccessibleName("Pencereyi Kapat")
        self.btn_close.setAccessibleDescription("Altyazı geçmişi penceresini kapatır.")
        self.btn_close.clicked.connect(self.accept)

        btn_layout.addWidget(self.btn_export_srt)
        btn_layout.addWidget(self.btn_export_txt)
        btn_layout.addWidget(self.btn_clear)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_close)

        layout.addLayout(btn_layout)

    def _populate_table(self):
        entries = self.history.get_all()
        self.table.setRowCount(len(entries))
        for row, item in enumerate(entries):
            time_item = QTableWidgetItem(item.get("timestamp", ""))
            time_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            src_item = QTableWidgetItem(item.get("source", ""))
            tgt_item = QTableWidgetItem(item.get("target", ""))

            self.table.setItem(row, 0, time_item)
            self.table.setItem(row, 1, src_item)
            self.table.setItem(row, 2, tgt_item)

        if len(entries) > 0:
            self.table.scrollToBottom()

    def _export_srt(self):
        entries = self.history.get_all()
        if not entries:
            QMessageBox.information(self, "Bilgi", "Bellekte kaydedilecek altyazı bulunmuyor.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Altyazıyı SRT Olarak Kaydet", "GroundEar_Altyazi.srt", "SubRip Altyazı (*.srt)"
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                for idx, item in enumerate(entries, 1):
                    start_str = format_srt_timestamp(item["start"])
                    end_str = format_srt_timestamp(item["end"])
                    tgt = item["target"]
                    f.write(f"{idx}\n{start_str} --> {end_str}\n{tgt}\n\n")

            QMessageBox.information(self, "Başarılı", f"Altyazı başarıyla SRT olarak kaydedildi!\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Dosya kaydedilemedi:\n{e}")

    def _export_txt(self):
        entries = self.history.get_all()
        if not entries:
            QMessageBox.information(self, "Bilgi", "Bellekte kaydedilecek metin bulunmuyor.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Konuşma Dökümünü TXT Olarak Kaydet", "GroundEar_Dokum.txt", "Metin Dosyası (*.txt)"
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                for item in entries:
                    t = item.get("timestamp", "")
                    src = item.get("source", "")
                    tgt = item.get("target", "")
                    f.write(f"[{t}] {src}\n      ➔ {tgt}\n\n")

            QMessageBox.information(self, "Başarılı", f"Döküm başarıyla TXT olarak kaydedildi!\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Dosya kaydedilemedi:\n{e}")

    def _clear_history(self):
        confirm = QMessageBox.question(
            self, "Onay", "RAM belleğindeki tüm altyazı geçmişi silinecektir. Emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            self.history.clear()
            self._populate_table()
