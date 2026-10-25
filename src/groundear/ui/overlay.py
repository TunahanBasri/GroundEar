"""
GroundEar :: Modern Kontrol Paneli ve Şeffaf Sinematik Altyazı Arayüzü (PySide6).
Saf yerel C++ Qt motoru ile çalışır (Sıfır Electron hantallığı, ~40MB RAM).
Ses karıştırıcı (Audio Mixer/Device Selector), Mini VU Metre ve Sinematik Altyazı Barı içerir.
"""
import os
import sys
from typing import Dict, Any, List, Optional

try:
    from PySide6.QtCore import Qt, Signal, QPoint, QTimer, QRect, QEvent, QSettings
    from PySide6.QtWidgets import (
        QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout,
        QComboBox, QPushButton, QProgressBar, QFrame, QSizePolicy,
        QSlider, QCheckBox, QTabWidget, QMessageBox, QGraphicsDropShadowEffect,
        QSizeGrip, QMenu, QColorDialog, QScrollArea
    )
    from PySide6.QtGui import QFont, QColor, QPainter, QPen, QBrush, QMouseEvent, QIcon, QShortcut, QKeySequence
    HAS_GUI = True
    HAS_QT = True
    QT_BINDING = "PySide6"
except ImportError:
    HAS_GUI = False
    HAS_QT = False
    QT_BINDING = None
    QShortcut = QKeySequence = None
    class QEvent:
        class Type:
            MouseButtonPress = 2
            MouseButtonRelease = 3
            MouseMove = 5
    class QWidget:
        def __init__(self, *args, **kwargs): pass
        def setVisible(self, *args): pass
        def isVisible(self): return False
        def hide(self): pass
        def show(self): pass
        def setWindowTitle(self, *args): pass
        def resize(self, *args): pass
        def setStyleSheet(self, *args): pass
        def setLayout(self, *args): pass
        def setGeometry(self, *args): pass
        def setWindowFlags(self, *args): pass
        def setAttribute(self, *args): pass
    class QLabel(QWidget):
        def __init__(self, *args, **kwargs): pass
        def setText(self, *args): pass
        def text(self): return ""
        def setFont(self, *args): pass
        def setAlignment(self, *args): pass
        def setObjectName(self, *args): pass
    class QApplication:
        def __init__(self, *args): pass
        def exec(self): return 0
        @staticmethod
        def primaryScreen():
            class DummyScreen:
                def geometry(self):
                    class DummyGeom:
                        width = lambda self: 1920
                        height = lambda self: 1080
                    return DummyGeom()
            return DummyScreen()
    def Signal(*args):
        class DummySignal:
            def connect(self, *args): pass
            def emit(self, *args): pass
            def blockSignals(self, *args): pass
        return DummySignal()
    QColor = lambda *args: None
    QPainter = QPen = QBrush = QMouseEvent = QPoint = QRect = QGraphicsDropShadowEffect = None
    QVBoxLayout = QHBoxLayout = QComboBox = QPushButton = QProgressBar = QFrame = QSizePolicy = QTabWidget = QWidget
    QScrollArea = QColorDialog = QSizeGrip = QMenu = QSlider = QCheckBox = QWidget
    class QTimer:
        def __init__(self, *args): pass
        def setSingleShot(self, *args): pass
        timeout = Signal()
        def start(self, *args): pass
    class QFont:
        Weight = type('Weight', (), {'Bold': 75})
        def __init__(self, *args): pass
    class Qt:
        WindowType = type('WindowType', (), {'FramelessWindowHint': 1, 'WindowStaysOnTopHint': 2, 'Tool': 3})
        WidgetAttribute = type('WidgetAttribute', (), {'WA_TranslucentBackground': 1})
        AlignmentFlag = type('AlignmentFlag', (), {'AlignCenter': 1, 'AlignLeft': 2, 'AlignVCenter': 4})
        TextFlag = type('TextFlag', (), {'TextWordWrap': 1})
        MouseButton = type('MouseButton', (), {'LeftButton': 1})

# --- MODERN SİNEMATİK KOYU TEMA PALETİ ---
THEME_BG = "#000000"           # Pure Black
THEME_SURFACE = "#1C1C1E"      # Grouped Background
THEME_ELEVATED = "#2C2C2E"     # Elevated Background
THEME_ACCENT_BLUE = "#0A84FF"  # iOS Blue
THEME_ACCENT_HOVER = "#409CFF"
THEME_TEXT = "#FFFFFF"         # Pure White
THEME_TEXT_MUTED = "#8E8E93"   # iOS Secondary Gray
THEME_ACCENT_GREEN = "#30D158" # iOS Green

NEON_COLORS = [
    ("#FFFFFF", "Beyaz", "White"),
    ("#00F5FF", "Turkuaz", "Cyan"),
    ("#FFE600", "Sarı", "Yellow"),
    ("#39FF14", "Yeşil", "Lime"),
    ("#FF2A85", "Pembe", "Pink"),
]

from groundear.ui.i18n import t, set_ui_language, get_ui_language, SUPPORTED_UI_LANGUAGES


def play_accessibility_cue(cue_type: str = "ok"):
    """
    EAA 2025 / WCAG 2.2 Erişilebilirlik Sesli Geri Bildirimi (Audio Cue).
    Kullanıcı kısayol tuşuna bastığında (tam ekran oyun veya görme güçlüğü durumunda)
    ekrana bakmaya gerek kalmadan durum onayını sesle bildirir.
    """
    try:
        if sys.platform == "win32":
            import winsound
            if cue_type == "start":
                winsound.MessageBeep(winsound.MB_OK)
            elif cue_type == "stop":
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            elif cue_type == "lock":
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
            else:
                winsound.MessageBeep(winsound.MB_OK)
        else:
            print('\a', end='', flush=True)
    except Exception:
        pass


class ModernSubtitleWidget(QWidget):
    """
    Sinematik Çift Dilli Altyazı Gösterim Bileşeni.
    - 1. Satır: Orijinal Çince (13pt, Altın Sarısı #ffda79, Microsoft YaHei, Segoe UI)
    - 2. Satır: Önceki Türkçe Cümle (14pt, %60 Opaklık, Smart Roll Overflow)
    - 3. Satır: Akıcı Güncel Türkçe (18pt, Kalın Kar Beyazı #ffffff, Segoe UI, Roboto)
    Sıfır metin kırpılması (no-clipping), donanım gölgeli, otomatik sarmalı (WordWrap).
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.source_flag = "🇨🇳"
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 2, 8, 4)
        layout.setSpacing(2)

        self.lbl_zh = QLabel("")
        self.lbl_zh.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_zh.setWordWrap(True)
        self.lbl_zh.setStyleSheet("""
            QLabel {
                color: #ffda79;
                font-family: 'Microsoft YaHei', 'PingFang SC', 'Segoe UI', sans-serif;
                font-size: 13px;
                font-weight: 600;
                background: transparent;
            }
        """)

        # Hızlı konuşmalarda eski cümlenin erken silinmesini engelleyen taşma satırı (Smart Roll)
        self.lbl_tr_prev = QLabel("")
        self.lbl_tr_prev.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_tr_prev.setWordWrap(True)
        self.lbl_tr_prev.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.60);
                font-family: 'Segoe UI', 'Roboto', 'Arial', sans-serif;
                font-size: 14px;
                font-weight: 500;
                background: transparent;
            }
        """)
        self.lbl_tr_prev.hide()

        self.lbl_tr = QLabel("")
        self.lbl_tr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_tr.setWordWrap(True)
        self.lbl_tr.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-family: 'Segoe UI', 'Roboto', 'Arial', sans-serif;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }
        """)

        layout.addWidget(self.lbl_zh)
        layout.addWidget(self.lbl_tr_prev)
        layout.addWidget(self.lbl_tr)
        self.setLayout(layout)

        try:
            shadow_tr = QGraphicsDropShadowEffect(self)
            shadow_tr.setBlurRadius(8)
            shadow_tr.setColor(QColor(0, 0, 0, 245))
            shadow_tr.setOffset(0, 2)
            self.lbl_tr.setGraphicsEffect(shadow_tr)

            shadow_prev = QGraphicsDropShadowEffect(self)
            shadow_prev.setBlurRadius(6)
            shadow_prev.setColor(QColor(0, 0, 0, 220))
            shadow_prev.setOffset(0, 1)
            self.lbl_tr_prev.setGraphicsEffect(shadow_prev)

            shadow_zh = QGraphicsDropShadowEffect(self)
            shadow_zh.setBlurRadius(6)
            shadow_zh.setColor(QColor(0, 0, 0, 230))
            shadow_zh.setOffset(0, 1)
            self.lbl_zh.setGraphicsEffect(shadow_zh)
        except Exception:
            pass

    def set_source_language(self, src_code: str):
        try:
            from groundear.core.languages import get_language_flag
            self.source_flag = get_language_flag(src_code)
        except Exception:
            self.source_flag = "🌐"

    def set_bilingual(self, zh_text: str, tr_text: str, is_idle: bool = False):
        if is_idle:
            self.lbl_zh.setText("")
            self.lbl_tr.setText("")
            self.lbl_tr_prev.setText("")
            self.lbl_tr_prev.hide()
            return

        # Kaynak metin geldiyse anında güncelle (Canlı STT akışı)
        if zh_text and zh_text.strip():
            clean_zh = zh_text.strip()
            self.lbl_zh.setText(f"{self.source_flag} {clean_zh}")
            self.lbl_zh.show()

        # Türkçe çeviri geldiyse güncelle (gelmediyse eski çeviriyi ekranda tut, titreme yapma)
        if tr_text and tr_text.strip():
            clean_tr = tr_text.strip()
            curr_old = self.lbl_tr.text().strip()
            # Eğer halihazırda ekranda bir çeviri varsa ve yeni gelen farklı bir cümle ise
            # önceki cümleyi akıllı tampon (Smart Roll) olarak bir üst satıra kaydır
            if curr_old and curr_old != clean_tr:
                self.lbl_tr_prev.setText(curr_old)
                self.lbl_tr_prev.show()
            self.lbl_tr.setText(clean_tr)
            self.lbl_tr.show()

    def set_subtitle(self, text: str, is_idle: bool = False):
        self.set_bilingual("", text, is_idle)

    def apply_custom_style(
        self,
        font_size_pt: int = 18,
        font_family: str = "Segoe UI",
        tr_color: str = "#FFFFFF",
        tr_opacity_pct: int = 100,
        prev_color: str = "#00F5FF",
        prev_opacity_pct: int = 60
    ):
        zh_size = max(11, font_size_pt - 5)
        prev_size = max(12, font_size_pt - 4)

        def to_rgba(hex_code: str, opacity_pct: int) -> str:
            try:
                c = QColor(hex_code)
                if not c.isValid():
                    c = QColor("#FFFFFF")
                alpha = max(0.05, min(1.0, opacity_pct / 100.0))
                return f"rgba({c.red()}, {c.green()}, {c.blue()}, {alpha:.2f})"
            except Exception:
                return hex_code

        rgba_tr = to_rgba(tr_color, tr_opacity_pct)
        rgba_prev = to_rgba(prev_color, prev_opacity_pct)

        self.lbl_zh.setStyleSheet(f"""
            QLabel {{
                color: #ffda79;
                font-family: 'Microsoft YaHei', '{font_family}', sans-serif;
                font-size: {zh_size}px;
                font-weight: 600;
                background: transparent;
            }}
        """)
        self.lbl_tr_prev.setStyleSheet(f"""
            QLabel {{
                color: {rgba_prev};
                font-family: '{font_family}', sans-serif;
                font-size: {prev_size}px;
                font-weight: 500;
                background: transparent;
            }}
        """)
        self.lbl_tr.setStyleSheet(f"""
            QLabel {{
                color: {rgba_tr};
                font-family: '{font_family}', sans-serif;
                font-size: {font_size_pt}px;
                font-weight: bold;
                background: transparent;
            }}
        """)

    def calculate_needed_height(self, width: int) -> int:
        """Verilen genişlikte metinlerin dikeyde ezilmeden sığması için gereken piksel yüksekliğini hesaplar."""
        w = max(200, width - 36)
        total = 0
        if self.lbl_zh.isVisible() and self.lbl_zh.text().strip():
            fm = self.lbl_zh.fontMetrics()
            rect = fm.boundingRect(0, 0, w, 2000, int(Qt.TextFlag.TextWordWrap), self.lbl_zh.text())
            total += max(18, rect.height()) + 4
        if self.lbl_tr_prev.isVisible() and self.lbl_tr_prev.text().strip():
            fm = self.lbl_tr_prev.fontMetrics()
            rect = fm.boundingRect(0, 0, w, 2000, int(Qt.TextFlag.TextWordWrap), self.lbl_tr_prev.text())
            total += max(20, rect.height()) + 4
        if self.lbl_tr.isVisible() and self.lbl_tr.text().strip():
            fm = self.lbl_tr.fontMetrics()
            rect = fm.boundingRect(0, 0, w, 2000, int(Qt.TextFlag.TextWordWrap), self.lbl_tr.text())
            total += max(24, rect.height()) + 4
        return max(30, total)
BilingualSubtitleWidget = ModernSubtitleWidget


class SubtitleOverlay(QWidget):
    """
    Şeffaf, ekranın istenen yerine sürüklenebilir, canlı VU metre ve durum çubuğu
    barındıran modern sinematik altyazı penceresi.
    """

    update_text_signal = Signal(str)
    update_bilingual_signal = Signal(str, str)
    update_level_signal = Signal(int)
    update_status_signal = Signal(str, str)
    request_open_panel = Signal()
    compact_mode_changed = Signal(bool)
    lock_state_changed = Signal(bool)

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__()
        self.config = config or {}
        self._drag_pos = None
        self._resizing = False
        self._resize_edge = None
        self._resize_start_pos = None
        self._drag_start_geo = None
        self._auto_expanding = False

        from groundear.ui.history_dialog import SubtitleHistoryManager
        self.history_manager = SubtitleHistoryManager()
        self.settings = QSettings("GroundEar", "Overlay")
        self._current_font_size = self.settings.value("font_size", 18, type=int)
        self._current_opacity_pct = self.settings.value("opacity", 85, type=int)
        self._current_font_family = self.settings.value("font_family", "Segoe UI", type=str)
        self._current_tr_color = self.settings.value("sub_tr_color", self.config.get("ui", {}).get("sub_tr_color", "#FFFFFF"), type=str)
        self._current_tr_opacity = self.settings.value("sub_tr_opacity", self.config.get("ui", {}).get("sub_tr_opacity", 100), type=int)
        self._current_prev_color = self.settings.value("sub_prev_color", self.config.get("ui", {}).get("sub_prev_color", "#00F5FF"), type=str)
        self._current_prev_opacity = self.settings.value("sub_prev_opacity", self.config.get("ui", {}).get("sub_prev_opacity", 60), type=int)
        self._compact_mode = self.settings.value("compact_mode", self.config.get("ui", {}).get("compact_mode", False), type=bool)
        self._is_locked = False
        self._last_error_message = ""

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setMouseTracking(True)

        # Tam ekran oyun ve pencereli modlarda en üstte kalma garantisi (Topmost Z-order Watcher)
        if sys.platform == "win32":
            self._topmost_timer = QTimer(self)
            self._topmost_timer.setInterval(2000)
            self._topmost_timer.timeout.connect(self._reassert_topmost)
            self._topmost_timer.start()

        # Ana Kapsayıcı Kart (Modern Koyu Yarı-Saydam Kutu)
        self.main_frame = QFrame(self)
        self.main_frame.setObjectName("overlayFrame")
        self.main_frame.setMouseTracking(True)
        self._update_overlay_style()

        card_layout = QVBoxLayout(self.main_frame)
        card_layout.setContentsMargins(12, 4 if self._compact_mode else 6, 12, 6 if self._compact_mode else 8)
        card_layout.setSpacing(4)

        # 1. Üst Mini Durum Çubuğu (Kapsayıcı QWidget - Sinematik Oyun Modunda gizlenebilir)
        self.top_bar_widget = QWidget(self.main_frame)
        self.top_bar_widget.setObjectName("topBarWidget")
        top_bar = QHBoxLayout(self.top_bar_widget)
        top_bar.setContentsMargins(0, 0, 0, 0)
        top_bar.setSpacing(8)

        self.lbl_live = QLabel(t("status_preparing"))
        self.lbl_live.setObjectName("badgeLive")
        self.lbl_live.setStyleSheet("color: #f39c12; font-weight: bold;")
        self.lbl_live.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lbl_live.setToolTip("Durum ve hata detayları için tıklayın")
        self.lbl_live.setAccessibleName("Canlı Çeviri ve Sistem Durumu")
        self.lbl_live.setAccessibleDescription("Canlı ses dinleme ve çeviri akışının güncel durumunu gösterir.")
        self.lbl_live.mousePressEvent = self._on_status_clicked

        cfg_src = self.settings.value("source_lang", self.config.get("translation", {}).get("source_lang", "zh"), type=str)
        cfg_tgt = self.settings.value("target_lang", self.config.get("translation", {}).get("target_lang", "tr"), type=str)
        try:
            from groundear.core.languages import get_language_display_tag
            init_badge = get_language_display_tag(cfg_src, cfg_tgt)
        except Exception:
            init_badge = "🇨🇳 ZH ➔ 🇹🇷 TR"
        self.lbl_lang = QLabel(init_badge)
        self.lbl_lang.setObjectName("badgeLang")
        self.lbl_lang.setAccessibleName("Aktif Dil Çifti")

        self.mini_vu = QProgressBar()
        self.mini_vu.setObjectName("miniVu")
        self.mini_vu.setRange(0, 100)
        self.mini_vu.setValue(0)
        self.mini_vu.setTextVisible(False)
        self.mini_vu.setAccessibleName("Mini Ses Giriş Düzeyi Göstergesi")

        self.lbl_drag_hint = QLabel(t("overlay_drag_hint"))
        self.lbl_drag_hint.setStyleSheet(f"color: {THEME_TEXT_MUTED}; font-size: 10px;")
        self.lbl_drag_hint.setAccessibleName("Pencere Taşıma ve Kilit Göstergesi")

        top_bar.addWidget(self.lbl_live)
        top_bar.addWidget(self.lbl_lang)
        top_bar.addWidget(self.mini_vu)
        top_bar.addWidget(self.lbl_drag_hint)
        top_bar.addStretch()

        self.btn_panel = QPushButton(t("overlay_settings_btn"))
        self.btn_panel.setObjectName("miniBtn")
        self.btn_panel.setToolTip(t("control_panel_title"))
        self.btn_panel.setAccessibleName("Altyazı Ayarları")
        self.btn_panel.setAccessibleDescription("Kontrol masası ayarlar penceresini açar.")
        self.btn_panel.clicked.connect(self.request_open_panel.emit)
        top_bar.addWidget(self.btn_panel)

        self.btn_close = QPushButton("✕")
        self.btn_close.setObjectName("miniBtn")
        self.btn_close.setToolTip(t("overlay_hide_tip"))
        self.btn_close.setAccessibleName("Altyazı Penceresini Kapat")
        self.btn_close.setAccessibleDescription("Altyazı penceresini ekrandan gizler.")
        self.btn_close.clicked.connect(self.hide)
        top_bar.addWidget(self.btn_close)

        card_layout.addWidget(self.top_bar_widget)
        self.top_bar_widget.setVisible(not self._compact_mode)

        # 2. Altyazı Metin Alanı (Tertemiz başlangıç, animasyonsuz, sinematik)
        self.label = ModernSubtitleWidget(self)
        self.label.set_source_language(cfg_src)
        self.label.set_subtitle("", is_idle=True)

        card_layout.addWidget(self.label)

        # 3. Sağ Alt Köşe Yeniden Boyutlandırma Tutamacı (QSizeGrip)
        self.size_grip = QSizeGrip(self.main_frame)
        self.size_grip.setFixedSize(16, 16)
        self.size_grip.setToolTip("Pencereyi Yeniden Boyutlandır (Resize)")
        self.size_grip.setCursor(Qt.CursorShape.SizeFDiagCursor)
        self.size_grip.setStyleSheet("QSizeGrip { background: transparent; image: none; }")

        # 4. Kilit Modu (Click-Through) Uyarı ve Çıkış Kısayolu Rozeti (Oyun Modunda dahi daima görünür)
        self.lock_banner = QLabel("", self.main_frame)
        self.lock_banner.setObjectName("lockBanner")
        self.lock_banner.setMouseTracking(True)
        self.lock_banner.setVisible(False)
        self.lock_banner.setStyleSheet("""
            QLabel#lockBanner {
                background-color: rgba(220, 38, 38, 0.94);
                color: #FFFFFF;
                font-family: -apple-system, 'Segoe UI', Roboto, sans-serif;
                font-weight: bold;
                font-size: 11px;
                padding: 4px 10px;
                border-radius: 6px;
                border: 1px solid rgba(255, 255, 255, 0.45);
            }
        """)

        self._lock_banner_timer = QTimer(self)
        self._lock_banner_timer.setSingleShot(True)
        self._lock_banner_timer.timeout.connect(self._settle_lock_banner)

        # Linux ve Windows için uygulama seviyesi kısayollar (ApplicationShortcut)
        try:
            if QShortcut is not None and QKeySequence is not None:
                self._sc_lock_1 = QShortcut(QKeySequence("Ctrl+Alt+L"), self)
                self._sc_lock_1.setContext(Qt.ShortcutContext.ApplicationShortcut)
                self._sc_lock_1.activated.connect(self.toggle_lock_click_through)

                self._sc_lock_2 = QShortcut(QKeySequence("Ctrl+Shift+L"), self)
                self._sc_lock_2.setContext(Qt.ShortcutContext.ApplicationShortcut)
                self._sc_lock_2.activated.connect(self.toggle_lock_click_through)

                self._sc_lock_3 = QShortcut(QKeySequence("F8"), self)
                self._sc_lock_3.setContext(Qt.ShortcutContext.ApplicationShortcut)
                self._sc_lock_3.activated.connect(self.toggle_lock_click_through)
        except Exception:
            pass

        # Pencere ana yerleşimi
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(self.main_frame)
        self.setLayout(root_layout)

        # Sessizlik zamanlayıcısı (Altyazıyı ekranda tutar)
        self.clear_timer = QTimer(self)
        self.clear_timer.setSingleShot(True)
        self.clear_timer.timeout.connect(self._clear_subtitle)

        # Boyut ve konumlandırma (Kullanıcının kaydettiği boyut ve konum)
        saved_w = self.settings.value("overlay_width", 980, type=int)
        saved_h = self.settings.value("overlay_height", 155, type=int)
        width = max(380, saved_w)
        height = max(80, saved_h)
        saved_x = self.settings.value("pos_x", None, type=int)
        saved_y = self.settings.value("pos_y", None, type=int)
        restored = False
        if saved_x is not None and saved_y is not None:
            for scr in QApplication.screens():
                if scr.geometry().contains(saved_x + 50, saved_y + 50):
                    self.setGeometry(saved_x, saved_y, width, height)
                    restored = True
                    break
        if not restored:
            screen = QApplication.primaryScreen().geometry()
            x = int((screen.width() - width) / 2)
            y = int(screen.height() * 0.76)
            self.setGeometry(x, y, width, height)

        # Dinamik minimum boyut eşiğini yazı boyutuna göre hesapla
        self.update_minimum_dimensions(self._current_font_size)

        # Sinyal bağlantıları
        self.update_text_signal.connect(self._set_text)
        self.update_bilingual_signal.connect(self._set_bilingual_text)
        self.update_level_signal.connect(self._set_audio_level)
        self.update_status_signal.connect(self.update_status_badge)

        # Taşıma ve Sürükleme Olay Filtreleri (Wayland, X11 ve Windows Uyumlu)
        drag_widgets = [
            self, self.main_frame, self.label,
            getattr(self.label, 'lbl_zh', None),
            getattr(self.label, 'lbl_tr_prev', None),
            getattr(self.label, 'lbl_tr', None),
            self.lbl_drag_hint, self.lbl_live, self.lbl_lang
        ]
        for w in drag_widgets:
            if w is not None:
                w.installEventFilter(self)

        try:
            self.btn_panel.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        except Exception:
            pass

        # Başlangıç stillerini uygula
        self.apply_custom_style(
            self._current_font_size, self._current_opacity_pct, self._current_font_family,
            self._current_tr_color, self._current_tr_opacity,
            self._current_prev_color, self._current_prev_opacity,
            self._compact_mode
        )

    def _get_resize_edge(self, global_pos: QPoint) -> Optional[str]:
        """Fare pozisyonunun pencere kenarında/köşesinde olup olmadığını tespit eder."""
        if getattr(self, "_is_locked", False):
            return None
        local_pos = self.mapFromGlobal(global_pos)
        x = local_pos.x()
        y = local_pos.y()
        w = self.width()
        h = self.height()
        margin = 12

        if x < 0 or y < 0 or x > w or y > h:
            return None

        on_right = (x >= w - margin)
        on_bottom = (y >= h - margin)

        if on_right and on_bottom:
            return "bottom-right"
        elif on_right:
            return "right"
        elif on_bottom:
            return "bottom"
        return None

    def eventFilter(self, obj, event):
        """Çocuk bileşenlerden gelen fare tıklama/sürükleme ve kenar boyutlandırma olaylarını yönetir."""
        if obj in (getattr(self, 'btn_panel', None), getattr(self, 'btn_close', None)):
            return super().eventFilter(obj, event)

        try:
            ev_type = event.type()
            if ev_type == QEvent.Type.MouseMove:
                if event.buttons() == Qt.MouseButton.NoButton and not self._is_locked:
                    edge = self._get_resize_edge(event.globalPosition().toPoint())
                    if edge == "bottom-right":
                        self.setCursor(Qt.CursorShape.SizeFDiagCursor)
                    elif edge == "right":
                        self.setCursor(Qt.CursorShape.SizeHorCursor)
                    elif edge == "bottom":
                        self.setCursor(Qt.CursorShape.SizeVerCursor)
                    else:
                        self.setCursor(Qt.CursorShape.SizeAllCursor)
                elif event.buttons() == Qt.MouseButton.LeftButton:
                    if getattr(self, "_resizing", False) and self._resize_start_pos and self._drag_start_geo:
                        delta = event.globalPosition().toPoint() - self._resize_start_pos
                        new_w = self._drag_start_geo.width()
                        new_h = self._drag_start_geo.height()
                        if "right" in str(self._resize_edge):
                            new_w += delta.x()
                        if "bottom" in str(self._resize_edge):
                            new_h += delta.y()
                        self.resize(max(self.minimumWidth(), new_w), max(self.minimumHeight(), new_h))
                        return True
                    elif self._drag_pos is not None:
                        self.move(event.globalPosition().toPoint() - self._drag_pos)
                        return True

            elif ev_type == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.LeftButton and not self._is_locked:
                    edge = self._get_resize_edge(event.globalPosition().toPoint())
                    if edge:
                        self._resizing = True
                        self._resize_edge = edge
                        self._resize_start_pos = event.globalPosition().toPoint()
                        self._drag_start_geo = self.geometry()
                        return True
                    else:
                        handle = self.windowHandle()
                        if handle is not None and hasattr(handle, "startSystemMove"):
                            try:
                                if handle.startSystemMove():
                                    return True
                            except Exception:
                                pass
                        self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                        return True

            elif ev_type == QEvent.Type.MouseButtonRelease:
                if getattr(self, "_resizing", False):
                    self._resizing = False
                    self._resize_edge = None
                    if hasattr(self, "settings"):
                        self.settings.setValue("overlay_width", self.width())
                        self.settings.setValue("overlay_height", self.height())
                self._drag_pos = None
                return True
        except Exception:
            pass

        return super().eventFilter(obj, event)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton and not self._is_locked:
            edge = self._get_resize_edge(event.globalPosition().toPoint())
            if edge:
                self._resizing = True
                self._resize_edge = edge
                self._resize_start_pos = event.globalPosition().toPoint()
                self._drag_start_geo = self.geometry()
                event.accept()
                return
            handle = self.windowHandle()
            if handle is not None and hasattr(handle, "startSystemMove"):
                try:
                    if handle.startSystemMove():
                        event.accept()
                        return
                except Exception:
                    pass
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if not self._is_locked:
            if event.buttons() == Qt.MouseButton.NoButton:
                edge = self._get_resize_edge(event.globalPosition().toPoint())
                if edge == "bottom-right":
                    self.setCursor(Qt.CursorShape.SizeFDiagCursor)
                elif edge == "right":
                    self.setCursor(Qt.CursorShape.SizeHorCursor)
                elif edge == "bottom":
                    self.setCursor(Qt.CursorShape.SizeVerCursor)
                else:
                    self.setCursor(Qt.CursorShape.SizeAllCursor)
            elif event.buttons() == Qt.MouseButton.LeftButton:
                if getattr(self, "_resizing", False) and self._resize_start_pos and self._drag_start_geo:
                    delta = event.globalPosition().toPoint() - self._resize_start_pos
                    new_w = self._drag_start_geo.width()
                    new_h = self._drag_start_geo.height()
                    if "right" in str(self._resize_edge):
                        new_w += delta.x()
                    if "bottom" in str(self._resize_edge):
                        new_h += delta.y()
                    self.resize(max(self.minimumWidth(), new_w), max(self.minimumHeight(), new_h))
                    event.accept()
                    return
                elif self._drag_pos is not None:
                    self.move(event.globalPosition().toPoint() - self._drag_pos)
                    event.accept()
                    return

    def mouseReleaseEvent(self, event: QMouseEvent):
        if getattr(self, "_resizing", False):
            self._resizing = False
            self._resize_edge = None
            if hasattr(self, "settings"):
                self.settings.setValue("overlay_width", self.width())
                self.settings.setValue("overlay_height", self.height())
        self._drag_pos = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._reposition_lock_banner()

    def contextMenuEvent(self, event):
        """Altyazı üzerine sağ tıklandığında açılan modern sinematik bağlam menüsü."""
        if getattr(self, "_is_locked", False):
            return
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1C1C1E;
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 0.18);
                border-radius: 8px;
                padding: 6px;
                font-family: -apple-system, 'Segoe UI', Roboto, sans-serif;
                font-size: 12px;
            }
            QMenu::item {
                padding: 6px 20px 6px 12px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #2C2C2E;
                color: #00F5FF;
            }
            QMenu::separator {
                height: 1px;
                background: rgba(255, 255, 255, 0.12);
                margin: 4px 6px;
            }
        """)
        act_panel = menu.addAction(t("menu_open_panel", "⚙️ Kontrol Masasını Aç"))
        act_compact = menu.addAction(t("menu_toggle_compact", "🎮 Sinematik Oyun Modu"))
        act_compact.setCheckable(True)
        act_compact.setChecked(getattr(self, "_compact_mode", False))
        act_lock = menu.addAction(t("menu_toggle_lock", "🔒 Tıklama Geçirgenliği (Oyun Kilidi)"))
        menu.addSeparator()
        act_clear = menu.addAction(t("menu_clear_sub", "🧹 Altyazıyı Temizle"))
        act_hide = menu.addAction(t("menu_hide_overlay", "✕ Altyazıyı Gizle"))

        action = menu.exec(event.globalPos())
        if action == act_panel:
            self.request_open_panel.emit()
        elif action == act_compact:
            self.set_compact_mode(not self._compact_mode)
        elif action == act_lock:
            self.toggle_lock_click_through()
        elif action == act_clear:
            self._clear_subtitle()
        elif action == act_hide:
            self.hide()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "size_grip") and self.size_grip:
            self.size_grip.move(self.width() - 18, self.height() - 18)
            self.size_grip.raise_()
        if hasattr(self, "settings") and not getattr(self, "_auto_expanding", False):
            self.settings.setValue("overlay_width", self.width())
            self.settings.setValue("overlay_height", self.height())

    def update_minimum_dimensions(self, font_size_pt: int):
        """Yazı boyutuyla orantılı olarak pencerenin minimum güvenli boyutunu belirler."""
        top_bar_h = 0 if getattr(self, "_compact_mode", False) else 34
        min_w = max(380, int(font_size_pt * 18))
        min_h = max(70 if getattr(self, "_compact_mode", False) else 95, top_bar_h + int(font_size_pt * 2.8) + 16)
        self.setMinimumSize(min_w, min_h)
        new_w = max(self.width(), min_w)
        new_h = max(self.height(), min_h)
        if new_w != self.width() or new_h != self.height():
            self.resize(new_w, new_h)

    def set_compact_mode(self, enabled: bool):
        """Sinematik Oyun Modu: Üst mini barı gizler veya açar."""
        self._compact_mode = enabled
        if hasattr(self, "settings"):
            self.settings.setValue("compact_mode", enabled)
        if hasattr(self, "top_bar_widget"):
            self.top_bar_widget.setVisible(not enabled)
        if hasattr(self, "main_frame"):
            layout = self.main_frame.layout()
            if layout:
                layout.setContentsMargins(12, 4 if enabled else 6, 12, 6 if enabled else 8)
        self.update_minimum_dimensions(self._current_font_size)
        try:
            self.compact_mode_changed.emit(enabled)
        except Exception:
            pass

    def _check_and_expand_for_text(self):
        """Yapay zeka uzun cümle yazarken pencerenin dikeyde sıkışmasını engeller (Zero-Squeeze Engine)."""
        try:
            needed_text_h = self.label.calculate_needed_height(self.width())
            top_bar_h = 0 if getattr(self, "_compact_mode", False) else 34
            padding = 20
            total_needed = top_bar_h + needed_text_h + padding
            if total_needed > self.height():
                self._auto_expanding = True
                self.resize(self.width(), total_needed)
                self._auto_expanding = False
        except Exception:
            pass

    def _restore_saved_height(self):
        """Cümle temizlendiğinde kullanıcının kaydettiği varsayılan pencere yüksekliğine geri döner."""
        try:
            saved_h = self.settings.value("overlay_height", 155, type=int) if hasattr(self, "settings") else 155
            min_h = self.minimumHeight()
            target_h = max(min_h, saved_h)
            if self.height() > target_h:
                self._auto_expanding = True
                self.resize(self.width(), target_h)
                self._auto_expanding = False
        except Exception:
            pass

    def _update_overlay_style(self):
        alpha = int(max(20, min(100, self._current_opacity_pct)) * 2.55)
        self.main_frame.setStyleSheet(f"""
            QFrame#overlayFrame {{
                background-color: rgba(28, 28, 30, {alpha});
                border: 1px solid rgba(255, 255, 255, 30);
                border-radius: 14px;
            }}
            QLabel#badgeLive {{
                color: {THEME_ACCENT_GREEN};
                font-weight: bold;
                font-size: 11px;
            }}
            QLabel#badgeLang {{
                background-color: rgba(255, 255, 255, 30);
                color: #ffffff;
                border-radius: 6px;
                padding: 1px 7px;
                font-size: 11px;
                font-weight: bold;
            }}
            QProgressBar#miniVu {{
                background-color: rgba(255, 255, 255, 20);
                border-radius: 3px;
                max-height: 5px;
                min-height: 5px;
                min-width: 55px;
                max-width: 55px;
            }}
            QProgressBar#miniVu::chunk {{
                background-color: {THEME_ACCENT_GREEN};
                border-radius: 3px;
            }}
            QPushButton#miniBtn {{
                background-color: transparent;
                color: {THEME_TEXT_MUTED};
                border: none;
                border-radius: 4px;
                padding: 2px 6px;
                font-size: 12px;
            }}
            QPushButton#miniBtn:hover {{
                background-color: rgba(255, 255, 255, 30);
                color: #ffffff;
            }}
        """)

    def moveEvent(self, event):
        super().moveEvent(event)
        if hasattr(self, "settings"):
            self.settings.setValue("pos_x", self.x())
            self.settings.setValue("pos_y", self.y())

    def apply_custom_style(
        self,
        font_size_pt: int = 18,
        opacity_pct: int = 85,
        font_family: str = "Segoe UI",
        tr_color: str = "#FFFFFF",
        tr_opacity_pct: int = 100,
        prev_color: str = "#00F5FF",
        prev_opacity_pct: int = 60,
        compact_mode: Optional[bool] = None
    ):
        self._current_font_size = font_size_pt
        self._current_opacity_pct = opacity_pct
        self._current_font_family = font_family
        self._current_tr_color = tr_color
        self._current_tr_opacity = tr_opacity_pct
        self._current_prev_color = prev_color
        self._current_prev_opacity = prev_opacity_pct
        if compact_mode is not None:
            self._compact_mode = compact_mode

        if hasattr(self, "settings"):
            self.settings.setValue("font_size", font_size_pt)
            self.settings.setValue("opacity", opacity_pct)
            self.settings.setValue("font_family", font_family)
            self.settings.setValue("sub_tr_color", tr_color)
            self.settings.setValue("sub_tr_opacity", tr_opacity_pct)
            self.settings.setValue("sub_prev_color", prev_color)
            self.settings.setValue("sub_prev_opacity", prev_opacity_pct)
            if compact_mode is not None:
                self.settings.setValue("compact_mode", self._compact_mode)

        self._update_overlay_style()
        self.update_minimum_dimensions(font_size_pt)
        if hasattr(self, "top_bar_widget"):
            self.top_bar_widget.setVisible(not self._compact_mode)
        if hasattr(self, "label"):
            self.label.apply_custom_style(
                font_size_pt, font_family,
                tr_color, tr_opacity_pct,
                prev_color, prev_opacity_pct
            )

    def _reposition_lock_banner(self):
        """Pencere genişliği veya boyutu ne kadar değişirse değişsin kilit uyarısını ortalar ve görünür tutar."""
        if not hasattr(self, "lock_banner") or not self.lock_banner.isVisible():
            return
        available_w = max(140, self.main_frame.width() - 24)
        self.lock_banner.setMaximumWidth(available_w)
        self.lock_banner.adjustSize()
        bx = max(8, (self.main_frame.width() - self.lock_banner.width()) // 2)
        by = 6
        self.lock_banner.move(bx, by)
        self.lock_banner.raise_()

    def _settle_lock_banner(self):
        """Kilitlendikten sonra kullanıcıyı rahatsız etmeyecek kompakt kilit rozetine dönüştürür."""
        if not getattr(self, "_is_locked", False) or not hasattr(self, "lock_banner"):
            return
        self.lock_banner.setText(t("overlay_lock_banner_settled", "🔒 Kilitli (Çıkış: Ctrl+Alt+L)"))
        self.lock_banner.setStyleSheet("""
            QLabel#lockBanner {
                background-color: rgba(185, 28, 28, 0.90);
                color: #FFFFFF;
                font-family: -apple-system, 'Segoe UI', Roboto, sans-serif;
                font-weight: 600;
                font-size: 11px;
                padding: 3px 8px;
                border-radius: 5px;
                border: 1px solid rgba(255, 255, 255, 0.40);
            }
        """)
        self._reposition_lock_banner()

    def toggle_lock_click_through(self):
        """Altyazı penceresini kilitler veya kilidi açar (U2: Gerçek Win32 OS Click-through)."""
        self._is_locked = not getattr(self, "_is_locked", False)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, self._is_locked)
        if hasattr(Qt.WindowType, "WindowTransparentForInput"):
            self.setWindowFlag(Qt.WindowType.WindowTransparentForInput, self._is_locked)
            self.show()

        if sys.platform == "win32":
            try:
                import ctypes
                hwnd = int(self.winId())
                GWL_EXSTYLE = -20
                WS_EX_TRANSPARENT = 0x00000020
                WS_EX_LAYERED = 0x00080000
                GetWindowLongW = ctypes.windll.user32.GetWindowLongW
                SetWindowLongW = ctypes.windll.user32.SetWindowLongW
                ex_style = GetWindowLongW(hwnd, GWL_EXSTYLE)
                if self._is_locked:
                    SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style | WS_EX_TRANSPARENT | WS_EX_LAYERED)
                else:
                    SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style & ~WS_EX_TRANSPARENT)
            except Exception as e:
                pass

        if self._is_locked:
            self.lbl_drag_hint.setText(t("overlay_locked_hint"))
            self.lbl_drag_hint.setStyleSheet("color: #ff5252; font-weight: bold; font-size: 10px;")
            self.lbl_drag_hint.setAccessibleName("Pencere Kilitli (Click-Through Aktif)")
            play_accessibility_cue("lock")
            if hasattr(self, "lock_banner"):
                self.lock_banner.setText(t("overlay_lock_banner_initial", "🔒 OYUN KİLİDİ AKTİF · KİLİDİ AÇMAK İÇİN: Ctrl + Alt + L"))
                self.lock_banner.setStyleSheet("""
                    QLabel#lockBanner {
                        background-color: rgba(220, 38, 38, 0.95);
                        color: #FFFFFF;
                        font-family: -apple-system, 'Segoe UI', Roboto, sans-serif;
                        font-weight: bold;
                        font-size: 11px;
                        padding: 4px 12px;
                        border-radius: 6px;
                        border: 1px solid rgba(255, 255, 255, 0.55);
                    }
                """)
                self.lock_banner.show()
                self._reposition_lock_banner()
                if hasattr(self, "_lock_banner_timer"):
                    self._lock_banner_timer.start(4500)
        else:
            self.lbl_drag_hint.setText(t("overlay_drag_hint"))
            self.lbl_drag_hint.setStyleSheet(f"color: {THEME_TEXT_MUTED}; font-size: 10px;")
            self.lbl_drag_hint.setAccessibleName("Pencere Kilidi Açık (Taşınabilir)")
            play_accessibility_cue("ok")
            if hasattr(self, "_lock_banner_timer"):
                self._lock_banner_timer.stop()
            if hasattr(self, "lock_banner"):
                self.lock_banner.hide()

        # Kontrol masasına kilit durumunun değiştiğini bildir
        self.lock_state_changed.emit(self._is_locked)

    def retranslate_ui(self):
        """Arayüz dili değiştiğinde altyazı mini çubuğunun metinlerini günceller."""
        if hasattr(self, "btn_panel"):
            self.btn_panel.setText(t("overlay_settings_btn"))
            self.btn_panel.setToolTip(t("control_panel_title"))
        if hasattr(self, "btn_close"):
            self.btn_close.setToolTip(t("overlay_hide_tip"))
        if hasattr(self, "lbl_drag_hint"):
            self.lbl_drag_hint.setText(t("overlay_locked_hint") if self._is_locked else t("overlay_drag_hint"))
        if hasattr(self, "lock_banner") and self.lock_banner.isVisible():
            if hasattr(self, "_lock_banner_timer") and self._lock_banner_timer.isActive():
                self.lock_banner.setText(t("overlay_lock_banner_initial", "🔒 OYUN KİLİDİ AKTİF · KİLİDİ AÇMAK İÇİN: Ctrl + Alt + L"))
            else:
                self.lock_banner.setText(t("overlay_lock_banner_settled", "🔒 Kilitli (Çıkış: Ctrl+Alt+L)"))
            self._reposition_lock_banner()

    def _get_clear_timeout_ms(self, text: str = "") -> int:
        char_count = len(text) if text else 0
        # Dinamik okuma süresi: en az 3.0 sn, harf başına +0.065 sn ek süre
        dynamic_sec = max(3.0, 1.5 + (char_count * 0.065))
        sec = float(self.config.get("ui", {}).get("auto_clear_sec", dynamic_sec))
        return int(max(3.0, max(sec, dynamic_sec)) * 1000)

    def _set_bilingual_text(self, zh_text: str, tr_text: str):
        if (zh_text and zh_text.strip()) or (tr_text and tr_text.strip()):
            if not self.isVisible():
                self.show()
                self.raise_()
            self.label.set_bilingual(zh_text, tr_text, is_idle=False)
            self._check_and_expand_for_text()
            ttl_ms = self._get_clear_timeout_ms(tr_text or zh_text)
            self.clear_timer.start(ttl_ms)
            if hasattr(self, "history_manager") and tr_text and tr_text.strip():
                self.history_manager.add_entry(zh_text, tr_text)

    def _set_text(self, text: str):
        if text and text.strip():
            self.label.set_subtitle(text.strip(), is_idle=False)
            self._check_and_expand_for_text()
            ttl_ms = self._get_clear_timeout_ms(text)
            self.clear_timer.start(ttl_ms)

    def _clear_subtitle(self):
        # Sessizlik sonrası altyazıyı nazikçe temizle
        self.label.set_bilingual("", "", is_idle=True)
        self._restore_saved_height()

    def _reassert_topmost(self):
        """Win32 API ile tam ekran oyunlar üzerinde odak çalmadan Z-order tazeler."""
        if not self.isVisible() or sys.platform != "win32":
            return
        try:
            import ctypes
            hwnd = int(self.winId())
            # HWND_TOPMOST = -1, SWP_NOMOVE = 0x0002, SWP_NOSIZE = 0x0001, SWP_NOACTIVATE = 0x0010, SWP_SHOWWINDOW = 0x0040
            ctypes.windll.user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010 | 0x0040)
        except Exception:
            pass

    def _set_audio_level(self, level_pct: int):
        val = min(100, max(0, level_pct))
        self.mini_vu.setValue(val)
        if val > 15:
            self.lbl_live.setText("● AKTİF")
            self.lbl_live.setStyleSheet(f"color: {THEME_ACCENT_GREEN}; font-weight: bold;")
        else:
            self.lbl_live.setText("● CANLI")
            self.lbl_live.setStyleSheet(f"color: {THEME_ACCENT_BLUE}; font-weight: bold;")

    def update_bilingual(self, zh_text: str, tr_text: str):
        self.update_bilingual_signal.emit(zh_text, tr_text)

    def update_chinese_preview(self, zh_text: str):
        self.update_bilingual_signal.emit(zh_text, "")

    def update_chinese(self, zh_text: str):
        self.update_chinese_preview(zh_text)

    def update_subtitle(self, text: str):
        self.update_text_signal.emit(text)

    def update_audio_level(self, level_pct: int):
        self.update_level_signal.emit(level_pct)

    def update_status_badge(self, text: str, color_hex: str = "#00d2d3"):
        display_text = text
        tooltip_text = text
        if " — " in text:
            parts = text.split(" — ", 1)
            display_text = parts[0].strip()
            tooltip_text = text
        elif " - " in text and not text.startswith("-"):
            parts = text.split(" - ", 1)
            display_text = parts[0].strip()
            tooltip_text = text

        self.lbl_live.setText(display_text)
        self.lbl_live.setToolTip(tooltip_text)
        self.lbl_live.setStyleSheet(f"color: {color_hex}; font-weight: bold;")

    def update_status(self, text: str, color_hex: str = "#00d2d3", detail: str = ""):
        if detail:
            self._last_error_message = detail
        self.update_status_signal.emit(text, color_hex)

    def _on_status_clicked(self, event):
        """U11: Durum rozetine tıklandığında hata detayını ve log klasörünü açar."""
        text = self.lbl_live.text()
        if "Hata" in text or "⚠️" in text or getattr(self, "_last_error_message", None):
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("GroundEar — Sistem Durum & Hata Detayı")
            err_msg = getattr(self, "_last_error_message", "") or "Ayrıntılı hata kaydı bulunamadı."
            msg_box.setText(f"<b>Durum:</b> {text}<br><br><b>Hata / Log Açıklaması:</b><br><pre>{err_msg}</pre>")
            btn_open_logs = msg_box.addButton("📁 Log Klasörünü Aç", QMessageBox.ButtonRole.ActionRole)
            btn_close = msg_box.addButton("Kapat", QMessageBox.ButtonRole.RejectRole)
            msg_box.exec()
            if msg_box.clickedButton() == btn_open_logs:
                from pathlib import Path
                log_dir = Path(__file__).resolve().parent.parent.parent.parent / "logs"
                log_dir.mkdir(exist_ok=True)
                if sys.platform == "win32":
                    os.startfile(str(log_dir))
                elif sys.platform.startswith("linux"):
                    import subprocess
                    subprocess.Popen(["xdg-open", str(log_dir)])


    def set_language_badge(self, src_lang: str, tgt_lang: str):
        try:
            from groundear.core.languages import get_language_display_tag
            self.lbl_lang.setText(get_language_display_tag(src_lang, tgt_lang))
            if hasattr(self, "label") and hasattr(self.label, "set_source_language"):
                self.label.set_source_language(src_lang)
        except Exception:
            pass


class ControlPanel(QWidget):
    """
    Modern kontrol paneli.
    Ses aygıtı seçici (Mixer), dil çifti, motor seçimi ve canlı durum monitörü içerir.
    """

    on_device_changed = Signal(str)
    on_language_changed = Signal(str, str)
    on_stt_changed = Signal(str)
    on_engine_changed = Signal(str)
    on_vad_profile_changed = Signal(str)
    on_music_mode_toggled = Signal(bool)
    on_vocal_eq_toggled = Signal(bool)
    on_text_stitch_toggled = Signal(bool)
    on_beam_search_toggled = Signal(bool)
    on_toggle_pipeline = Signal(bool)
    update_level_signal = Signal(int)
    on_update_check_finished = Signal(object)

    def __init__(self, overlay: SubtitleOverlay, config: Dict[str, Any] = None):
        super().__init__()
        self.overlay = overlay
        self.config = config or {}
        self.is_active = False

        self.update_level_signal.connect(self._set_audio_level)
        self.on_update_check_finished.connect(self._handle_update_result)
        self.overlay.request_open_panel.connect(self.show_and_raise)
        self.overlay.lock_state_changed.connect(self._on_overlay_lock_changed)

        try:
            if QShortcut is not None and QKeySequence is not None:
                self._sc_panel_lock = QShortcut(QKeySequence("Ctrl+Alt+L"), self)
                self._sc_panel_lock.activated.connect(self.overlay.toggle_lock_click_through)
                self._sc_panel_lock_shift = QShortcut(QKeySequence("Ctrl+Shift+L"), self)
                self._sc_panel_lock_shift.activated.connect(self.overlay.toggle_lock_click_through)
        except Exception:
            pass

        self.setWindowTitle(t("control_panel_title"))
        
        # Simge (Icon) yükleme
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "app_icon.ico")
        if not os.path.exists(icon_path):
            # Frozen EXE veya alternatif yol
            icon_path = os.path.join(os.path.abspath("."), "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.resize(480, 600)
        self.setStyleSheet("""
            QWidget {
                background-color: #141416;
                color: #EDEDED;
                font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, sans-serif;
            }
            QFrame#card {
                background-color: #1B1B1E;
                border: none;
                border-radius: 10px;
                padding: 12px 14px;
            }
            QLabel {
                background: transparent;
                border: none;
            }
            QLabel#sectionHeader {
                color: #A1A1AA;
                font-size: 11px;
                font-weight: 600;
                letter-spacing: 0.6px;
                background: transparent;
                border: none;
                padding-bottom: 2px;
            }
            QLabel#sub {
                color: #71717A;
                font-size: 11px;
                line-height: 1.4;
                background: transparent;
                border: none;
            }
            QComboBox {
                background-color: #242429;
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-radius: 7px;
                padding: 8px 12px;
                color: #FAFAFA;
                font-size: 12px;
                font-weight: 500;
            }
            QComboBox:hover {
                background-color: #2B2B32;
                border: 1px solid rgba(255, 255, 255, 0.30);
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox QAbstractItemView {
                background-color: #1E1E22;
                border: 1px solid rgba(255, 255, 255, 0.14);
                selection-background-color: #2F2F36;
                color: #FAFAFA;
                border-radius: 8px;
                padding: 4px;
                outline: none;
            }
            QPushButton#primaryBtn {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                padding: 11px 18px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton#primaryBtn:hover {
                background-color: #1D4ED8;
            }
            QPushButton#primaryBtn[state="running"] {
                background-color: #DC2626;
            }
            QPushButton#primaryBtn[state="running"]:hover {
                background-color: #B91C1C;
            }
            QPushButton#secondaryBtn {
                background-color: #242429;
                color: #E4E4E7;
                border: none;
                border-radius: 8px;
                padding: 9px 14px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton#secondaryBtn:hover {
                background-color: #2E2E34;
            }
            /* --- WCAG 2.2 / EAA 2025 Klavye Odak (Focus Ring) ve Erişilebilirlik --- */
            QPushButton:focus {
                border: 1.5px solid rgba(255, 255, 255, 0.85);
                outline: none;
            }
            QComboBox:focus {
                border: 1.5px solid rgba(255, 255, 255, 0.85);
                outline: none;
            }
            QSlider:focus {
                border: 1px solid rgba(255, 255, 255, 0.60);
                border-radius: 4px;
            }
            QCheckBox:focus {
                color: #FFFFFF;
                outline: 1px dotted rgba(255, 255, 255, 0.70);
            }
            QTabBar::tab:focus {
                border: 1px solid rgba(255, 255, 255, 0.60);
            }
            QPushButton#primaryBtn {
                min-height: 24px;
            }
            QPushButton#secondaryBtn {
                min-height: 20px;
            }
            QComboBox {
                min-height: 20px;
            }
            QProgressBar {
                background-color: #242429;
                border: none;
                border-radius: 2px;
                height: 4px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #3B82F6;
                border-radius: 2px;
            }
            QSlider::groove:horizontal {
                height: 4px;
                background: #242429;
                border-radius: 2px;
            }
            QSlider::sub-page:horizontal {
                background: #3B82F6;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #EDEDED;
                border: none;
                width: 14px;
                margin-top: -5px;
                margin-bottom: -5px;
                border-radius: 7px;
            }
            QCheckBox {
                color: #E4E4E7;
                font-size: 12px;
                font-weight: 500;
                background: transparent;
            }
            QTabWidget::pane {
                border: none;
                background: transparent;
                padding: 0px;
                margin-top: 6px;
            }
            QTabBar {
                background: transparent;
                border: none;
            }
            QTabBar::tab {
                background-color: transparent;
                color: #71717A;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                margin-right: 4px;
                font-size: 12px;
                font-weight: 500;
            }
            QTabBar::tab:selected {
                background-color: #242429;
                color: #FFFFFF;
                font-weight: 600;
            }
            QTabBar::tab:hover:!selected {
                color: #D4D4D8;
                background-color: rgba(255, 255, 255, 0.03);
            }
        """)

        self.settings = QSettings("GroundEar", "Overlay")
        saved_ui_lang = self.settings.value("ui_language", "tr", type=str)
        set_ui_language(saved_ui_lang)
        self._init_ui()
        QTimer.singleShot(200, self._init_hotkeys)

    def showEvent(self, event):
        super().showEvent(event)
        # Onboarding Tour kontrolü: İlk açılışta interaktif spotlight turunu başlat
        if not getattr(self, "_onboarding_checked", False):
            self._onboarding_checked = True
            QTimer.singleShot(400, self._check_and_start_onboarding)

    def _check_and_start_onboarding(self):
        try:
            # config.yaml önceliği: Eğer config içinde onboarding_completed: false ise
            # QSettings'deki eski True değerini sıfırla ve turu ZORUNLU olarak başlat!
            completed_cfg = self.config.get("ui", {}).get("onboarding_completed", None)
            if completed_cfg is False:
                self.settings.setValue("onboarding_completed", False)
                should_run = True
            else:
                should_run = not self.settings.value("onboarding_completed", False, type=bool)

            if should_run:
                self.start_spotlight_tour()
        except Exception as e:
            logger.warning(f"Spotlight Tour başlatılamadı: {e}")

    def start_spotlight_tour(self):
        """Kullanıcıya interaktif rehber turunu başlatır."""
        try:
            from groundear.ui.spotlight_tour import SpotlightTourWidget
            if hasattr(self, "tabs"):
                self.tabs.setCurrentIndex(0)
                QApplication.processEvents()

            steps = [
                {
                    "widget": self.combo_devices,
                    "title": "1/6: Ses Kaynağı",
                    "desc": "Oyun veya video sesini yakalamak için sistem hoparlörünü (Loopback) buradan seçin."
                },
                {
                    "widget": self.audio_bar,
                    "title": "2/6: Ses Düzeyi",
                    "desc": "Oyun veya video başladığında bu çubuğun hareket ettiğini doğrulayarak ses sinyalini kontrol edin."
                },
                {
                    "widget": self.combo_vad_profile,
                    "title": "3/6: VAD Profili",
                    "desc": "Hızlı oyun diyalogları için 'Oyun (400ms)', anime veya şarkılar için 'Müzik (750ms)' seçin."
                },
                {
                    "widget": self.combo_tgt_lang,
                    "title": "4/6: Dil Ayarı",
                    "desc": "Orijinal ses dilini ve altyazının anlık çevrileceği hedef dili buradan belirleyin."
                },
                {
                    "widget": self.btn_overlay,
                    "title": "5/6: Altyazı Penceresi",
                    "desc": "Masaüstündeki şeffaf altyazı çubuğunun görünürlüğünü buradan dilediğiniz zaman açıp kapatabilirsiniz."
                },
                {
                    "widget": self.btn_download_model,
                    "title": "6/6: Model Yöneticisi",
                    "desc": "Çeviriye başlamadan önce buradan gerekli konuşma tanıma ve çeviri modellerinizi tek tıkla indirin. Modeller indikten sonra ana ekrandaki 'Canlı Çeviriyi Başlat' butonuyla çeviriyi başlatabilirsiniz.",
                    "btn_text": "Anladım, Modelleri Göster",
                    "on_enter": lambda: (self.tabs.setCurrentIndex(1), QApplication.processEvents())
                }
            ]
            self.tour_widget = SpotlightTourWidget(self, steps=steps)
            self.tour_widget.tour_completed.connect(self._on_tour_finished)
            self.tour_widget.start_tour()
        except Exception as e:
            logger.warning(f"Spotlight Tour başlatılamadı: {e}")

    def _on_tour_finished(self):
        try:
            self.settings.setValue("onboarding_completed", True)
            if "ui" in self.config:
                self.config["ui"]["onboarding_completed"] = True
            from pathlib import Path
            import yaml
            cfg_path = Path("config.yaml")
            if cfg_path.exists():
                try:
                    with open(cfg_path, "r", encoding="utf-8") as f:
                        cfg_data = yaml.safe_load(f) or {}
                    if "ui" not in cfg_data:
                        cfg_data["ui"] = {}
                    cfg_data["ui"]["onboarding_completed"] = True
                    with open(cfg_path, "w", encoding="utf-8") as f:
                        yaml.safe_dump(cfg_data, f, allow_unicode=True, sort_keys=False)
                except Exception:
                    pass
        except Exception:
            pass

    def show_and_raise(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        """Pencere kapatıldığında arka plandaki timer ve alt pencereleri temizleyerek süreci tamamen sonlandırır."""
        try:
            if hasattr(self, "hw_timer") and self.hw_timer:
                self.hw_timer.stop()
            if hasattr(self, "overlay") and self.overlay:
                self.overlay.close()
            app_inst = QApplication.instance()
            if app_inst:
                app_inst.quit()
        except Exception:
            pass
        super().closeEvent(event)

    def set_engine_status(self, status_type: str, text: str):
        """Durum rozetini pürüzsüz, fosforsuz saf tipografiyle günceller."""
        if not hasattr(self, "lbl_header_status"):
            return
        if status_type == "active":
            color = "#10B981"
        elif status_type == "busy":
            color = "#F59E0B"
        elif status_type == "error":
            color = "#EF4444"
        else:
            color = "#71717A"

        self.lbl_header_status.setText(f"●  {text}")
        self.lbl_header_status.setStyleSheet(f"""
            font-size: 11px;
            font-weight: 500;
            color: {color};
            background: transparent;
        """)

    def _init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # ── 1. Kompakt Entegre Header Bar (Pürüzsüz, Sınırsız) ─────────
        header_bar = QWidget()
        header_bar.setStyleSheet("background: transparent;")
        h_box = QHBoxLayout(header_bar)
        h_box.setContentsMargins(4, 2, 4, 4)
        h_box.setSpacing(8)

        # Sol: Temiz Marka ve Versiyon
        left_box = QHBoxLayout()
        left_box.setSpacing(8)

        lbl_logo = QLabel("GroundEar")
        lbl_logo.setStyleSheet("font-size: 15px; font-weight: 600; color: #FFFFFF; background: transparent;")
        lbl_logo.setToolTip("GroundEar: The ground has ears. Now your screen does too.")
        
        import groundear
        lbl_ver = QLabel(f"v{getattr(groundear, '__version__', '1.0.0')}")
        lbl_ver.setStyleSheet("""
            font-size: 11px;
            font-weight: 500;
            color: #71717A;
            background: transparent;
        """)

        left_box.addWidget(lbl_logo)
        left_box.addWidget(lbl_ver)
        h_box.addLayout(left_box)

        h_box.addStretch()

        # Rehber / Tanıtım Butonu
        self.btn_tour_guide = QPushButton(t("btn_tour_guide", "💡 Rehber"))
        self.btn_tour_guide.setObjectName("secondaryBtn")
        self.btn_tour_guide.setToolTip("GroundEar özelliklerini tanıtan interaktif turu başlat")
        self.btn_tour_guide.setStyleSheet("font-size: 11px; padding: 2px 8px; border-radius: 5px; background-color: #242429; color: #D4D4D8; border: 1px solid rgba(255, 255, 255, 0.12);")
        self.btn_tour_guide.clicked.connect(self.start_spotlight_tour)
        h_box.addWidget(self.btn_tour_guide)

        # Sağ: Canlı Durum Rozeti (Fosforsuz, şeffaf arka plan)
        self.lbl_header_status = QLabel(t("status_ready"))
        self.lbl_header_status.setStyleSheet("""
            font-size: 11px;
            font-weight: 500;
            color: #71717A;
            background: transparent;
        """)
        h_box.addWidget(self.lbl_header_status)

        main_layout.addWidget(header_bar)

        # ── 2. Sekmeler (Tabs) ─────────────────────────────────────────
        self.tabs = QTabWidget()

        # ── TAB 1: TEMEL (Self-explanatory Kart Düzeni) ────────────────
        tab_basic = QWidget()
        l_basic = QVBoxLayout(tab_basic)
        l_basic.setContentsMargins(4, 8, 4, 4)
        l_basic.setSpacing(10)

        # Kart: Ses Giriş Kaynağı
        card_audio = QFrame()
        card_audio.setObjectName("card")
        l_ca = QVBoxLayout(card_audio)
        l_ca.setSpacing(8)

        self.lbl_dev_header = QLabel(t("section_audio"))
        self.lbl_dev_header.setObjectName("sectionHeader")
        l_ca.addWidget(self.lbl_dev_header)

        self.combo_devices = QComboBox()
        self.combo_devices.addItem(t("default_audio_source", "Varsayılan Sistem Sesi (Loopback)"), "")
        self.combo_devices.setAccessibleName("Ses Giriş Kaynağı")
        self.combo_devices.setAccessibleDescription("Sistemden yakalanacak ses çıkış veya giriş aygıtını seçer.")
        self.combo_devices.currentIndexChanged.connect(self._on_dev_select)
        l_ca.addWidget(self.combo_devices)

        # Mini VU-Metre Barı
        vu_box = QHBoxLayout()
        vu_box.setSpacing(8)
        self.lbl_vu = QLabel(t("lbl_input_signal"))
        self.lbl_vu.setObjectName("sub")
        self.audio_bar = QProgressBar()
        self.audio_bar.setRange(0, 100)
        self.audio_bar.setValue(0)
        self.audio_bar.setAccessibleName("Ses Giriş Sinyali Yüzdesi")
        self.lbl_vu_pct = QLabel("0%")
        self.lbl_vu_pct.setObjectName("sub")
        self.lbl_vu_pct.setFixedWidth(28)
        vu_box.addWidget(self.lbl_vu)
        vu_box.addWidget(self.audio_bar, 1)
        vu_box.addWidget(self.lbl_vu_pct)
        l_ca.addLayout(vu_box)

        # Konuşma Algılama (VAD) Modu
        vad_row = QHBoxLayout()
        vad_row.setSpacing(8)
        self.lbl_vad_profile = QLabel(t("lbl_vad_profile", "Ses Algılama Modu:"))
        self.lbl_vad_profile.setObjectName("sub")
        self.combo_vad_profile = QComboBox()
        self.combo_vad_profile.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo_vad_profile.setAccessibleName("Ses Aktivite (VAD) Algılama Modu")
        self.combo_vad_profile.setAccessibleDescription("Konuşma akışını veya düşük gecikmeli aksiyon modunu seçer.")
        self.combo_vad_profile.addItem(t("vad_profile_music_anime"), "music_anime")
        self.combo_vad_profile.addItem(t("vad_profile_gaming"), "gaming")
        vad_row.addWidget(self.lbl_vad_profile)
        vad_row.addWidget(self.combo_vad_profile, 1)
        l_ca.addLayout(vad_row)

        self.lbl_vad_desc = QLabel()
        self.lbl_vad_desc.setObjectName("sub")
        self.lbl_vad_desc.setWordWrap(True)
        self.lbl_vad_desc.setStyleSheet("color: #71717A; font-size: 11px; margin-top: -2px;")
        l_ca.addWidget(self.lbl_vad_desc)

        saved_vad = ""
        if hasattr(self, "settings"):
            saved_vad = self.settings.value("vad_profile", "", type=str)
        if not saved_vad:
            saved_vad = self.config.get("vad", {}).get("profile", "music_anime")

        idx_v = 0
        for i in range(self.combo_vad_profile.count()):
            if self.combo_vad_profile.itemData(i) == saved_vad:
                idx_v = i
                break
        self.combo_vad_profile.setCurrentIndex(idx_v)
        self._update_vad_desc(saved_vad)
        self.combo_vad_profile.currentIndexChanged.connect(self._on_vad_profile_select)

        # Deneysel: Müzik / Şarkı Modu Onay Kutusu (Müzik videolarında VAD kilidini kaldırır)
        self.chk_music_mode = QCheckBox(t("chk_music_mode", "🎵 Deneysel: Müzik / Şarkı Modu"))
        self.chk_music_mode.setToolTip(t("chk_music_mode_tooltip", "Şarkılar ve müzik videolarındaki sözleri kesintisiz yakalamak için VAD kilidini kaldırır ve akıllı 4s pencereleme uygular."))
        self.chk_music_mode.setStyleSheet("""
            QCheckBox {
                color: #A1A1AA;
                font-size: 11px;
                spacing: 6px;
                margin-top: 6px;
            }
            QCheckBox:hover {
                color: #F4F4F5;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid #3F3F46;
                background: #18181B;
            }
            QCheckBox::indicator:hover {
                border-color: #6366F1;
            }
            QCheckBox::indicator:checked {
                background: #6366F1;
                border-color: #6366F1;
            }
        """)
        saved_music_mode = False
        if hasattr(self, "settings"):
            saved_music_mode = self.settings.value("music_mode", False, type=bool)
        self.chk_music_mode.setChecked(bool(saved_music_mode))
        self.chk_music_mode.toggled.connect(self._on_music_mode_toggled)
        l_ca.addWidget(self.chk_music_mode)

        # Bağımsız: Vokal EQ Parlatma Onay Kutusu (Bas kesme ve vokal parlatma)
        self.chk_vocal_eq = QCheckBox(t("chk_vocal_eq", "🎚️ Vokal EQ Parlatma (Bas Kesme & Netlik)"))
        self.chk_vocal_eq.setToolTip(t("chk_vocal_eq_tooltip", "Bateri ve bas enstrümanları kısıp şarkıcının sesini öne çıkarır (0ms gecikme)."))
        self.chk_vocal_eq.setStyleSheet("""
            QCheckBox {
                color: #A1A1AA;
                font-size: 11px;
                spacing: 6px;
                margin-top: 4px;
            }
            QCheckBox:hover {
                color: #F4F4F5;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid #3F3F46;
                background: #18181B;
            }
            QCheckBox::indicator:hover {
                border-color: #10B981;
            }
            QCheckBox::indicator:checked {
                background: #10B981;
                border-color: #10B981;
            }
        """)
        saved_vocal_eq = False
        if hasattr(self, "settings"):
            saved_vocal_eq = self.settings.value("vocal_eq_enabled", False, type=bool)
        self.chk_vocal_eq.setChecked(bool(saved_vocal_eq))
        self.chk_vocal_eq.toggled.connect(self._on_vocal_eq_toggled)
        l_ca.addWidget(self.chk_vocal_eq)

        # Bağımsız: Akıllı Metin Dikişi Onay Kutusu (Tekrar ve hece birleştirici)
        self.chk_text_stitch = QCheckBox(t("chk_text_stitch", "🧵 Akıllı Metin Dikişi (Hece & Kelime Birleştirici)"))
        self.chk_text_stitch.setToolTip(t("chk_text_stitch_tooltip", "Örtüşen ses bloklarındaki ardışık kelimeleri birleştirir; altyazıda kelime tekrarını ve hece kopmalarını önler."))
        self.chk_text_stitch.setStyleSheet("""
            QCheckBox {
                color: #A1A1AA;
                font-size: 11px;
                spacing: 6px;
                margin-top: 4px;
            }
            QCheckBox:hover {
                color: #F4F4F5;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid #3F3F46;
                background: #18181B;
            }
            QCheckBox::indicator:hover {
                border-color: #38BDF8;
            }
            QCheckBox::indicator:checked {
                background: #38BDF8;
                border-color: #38BDF8;
            }
        """)
        saved_text_stitch = False
        if hasattr(self, "settings"):
            saved_text_stitch = self.settings.value("text_stitch_enabled", False, type=bool)
        self.chk_text_stitch.setChecked(bool(saved_text_stitch))
        self.chk_text_stitch.toggled.connect(self._on_text_stitch_toggled)
        l_ca.addWidget(self.chk_text_stitch)

        # Bağımsız: Parakeet Beam Search Onay Kutusu (Genişletilmiş arama - 4 yol)
        self.chk_beam_search = QCheckBox(t("chk_beam_search", "🎯 Parakeet Beam Search (Genişletilmiş Arama - 4 Yol)"))
        self.chk_beam_search.setToolTip(t("chk_beam_search_tooltip", "Modelin en güçlü 4 olası kelime yolunu yarıştırarak hızlı şarkı ve kafiyelerde doğruluk oranını artırır."))
        self.chk_beam_search.setStyleSheet("""
            QCheckBox {
                color: #A1A1AA;
                font-size: 11px;
                spacing: 6px;
                margin-top: 4px;
            }
            QCheckBox:hover {
                color: #F4F4F5;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid #3F3F46;
                background: #18181B;
            }
            QCheckBox::indicator:hover {
                border-color: #8B5CF6;
            }
            QCheckBox::indicator:checked {
                background: #8B5CF6;
                border-color: #8B5CF6;
            }
        """)
        saved_beam_search = False
        if hasattr(self, "settings"):
            saved_beam_search = self.settings.value("beam_search_enabled", False, type=bool)
        self.chk_beam_search.setChecked(bool(saved_beam_search))
        self.chk_beam_search.toggled.connect(self._on_beam_search_toggled)
        l_ca.addWidget(self.chk_beam_search)

        l_basic.addWidget(card_audio)

        # Kart: Çeviri Hattı
        card_lang = QFrame()
        card_lang.setObjectName("card")
        l_cl = QVBoxLayout(card_lang)
        l_cl.setSpacing(8)

        self.lbl_lang_header = QLabel(t("section_lang"))
        self.lbl_lang_header.setObjectName("sectionHeader")
        l_cl.addWidget(self.lbl_lang_header)

        lang_row = QHBoxLayout()
        lang_row.setSpacing(8)

        self.combo_src_lang = QComboBox()
        self.combo_src_lang.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo_src_lang.setAccessibleName("Kaynak Dil")
        self.combo_src_lang.setAccessibleDescription("Videoda veya oyunda konuşulan kaynak dili seçer.")

        lbl_arrow = QLabel("→")
        lbl_arrow.setStyleSheet("color: #71717A; font-weight: bold; font-size: 15px; background: transparent;")

        self.combo_tgt_lang = QComboBox()
        self.combo_tgt_lang.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo_tgt_lang.setAccessibleName("Hedef Çeviri Dili")
        self.combo_tgt_lang.setAccessibleDescription("Altyazının çevrileceği hedef dili seçer.")

        try:
            from groundear.core.languages import get_supported_source_languages, get_supported_target_languages
            for code, name in get_supported_source_languages():
                self.combo_src_lang.addItem(name, code)
            for code, name in get_supported_target_languages():
                self.combo_tgt_lang.addItem(name, code)
        except Exception:
            pass

        default_src = self.settings.value("source_lang", self.config.get("translation", {}).get("source_lang", "zh"), type=str)
        default_tgt = self.settings.value("target_lang", self.config.get("translation", {}).get("target_lang", "tr"), type=str)
        for i in range(self.combo_src_lang.count()):
            if self.combo_src_lang.itemData(i) == default_src:
                self.combo_src_lang.setCurrentIndex(i)
                break
        for i in range(self.combo_tgt_lang.count()):
            if self.combo_tgt_lang.itemData(i) == default_tgt:
                self.combo_tgt_lang.setCurrentIndex(i)
                break

        self.combo_src_lang.currentIndexChanged.connect(self._on_lang_select)
        self.combo_tgt_lang.currentIndexChanged.connect(self._on_lang_select)
        if self.overlay is not None:
            self.overlay.set_language_badge(default_src, default_tgt)

        lang_row.addWidget(self.combo_src_lang, 1)
        lang_row.addWidget(lbl_arrow)
        lang_row.addWidget(self.combo_tgt_lang, 1)
        l_cl.addLayout(lang_row)

        l_basic.addWidget(card_lang)
        l_basic.addStretch()

        # ── TAB 2: MODELLER (Saf Tipografi, Sıfır Emoji) ───────────────
        tab_models = QWidget()
        l_models = QVBoxLayout(tab_models)
        l_models.setContentsMargins(4, 8, 4, 4)
        l_models.setSpacing(10)

        # Kart: STT
        card_stt = QFrame()
        card_stt.setObjectName("card")
        l_c_stt = QVBoxLayout(card_stt)
        l_c_stt.setSpacing(8)

        stt_header_row = QHBoxLayout()
        stt_header_row.setContentsMargins(0, 0, 0, 0)
        self.lbl_stt_title = QLabel(t("section_stt"))
        self.lbl_stt_title.setObjectName("sectionHeader")
        self.btn_download_stt = QPushButton(t("btn_model_hub"))
        self.btn_download_stt.setObjectName("secondaryBtn")
        self.btn_download_stt.setAccessibleName("STT Model Yöneticisini Aç")
        self.btn_download_stt.setAccessibleDescription("Yeni ses tanıma modelleri indirme ve ekleme penceresini açar.")
        self.btn_download_stt.clicked.connect(self._open_stt_downloader)
        stt_header_row.addWidget(self.lbl_stt_title)
        stt_header_row.addStretch()
        stt_header_row.addWidget(self.btn_download_stt)
        l_c_stt.addLayout(stt_header_row)

        self.combo_stt = QComboBox()
        self.combo_stt.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo_stt.setAccessibleName("Konuşma Tanıma (STT) Motoru")
        self.combo_stt.setAccessibleDescription("Sesi metne dönüştüren konuşma tanıma yapay zeka modelini seçer.")
        self.combo_stt.currentIndexChanged.connect(self._on_stt_select)
        self.combo_stt.activated.connect(self._on_stt_activated)
        l_c_stt.addWidget(self.combo_stt)

        self.lbl_stt_info = QLabel("Aktif ses tanıma motoru bilgisi yükleniyor...")
        self.lbl_stt_info.setObjectName("sub")
        self.lbl_stt_info.setWordWrap(True)
        l_c_stt.addWidget(self.lbl_stt_info)
        self.populate_stt_engines()
        l_models.addWidget(card_stt)

        # Kart: MT
        card_mt = QFrame()
        card_mt.setObjectName("card")
        l_c_mt = QVBoxLayout(card_mt)
        l_c_mt.setSpacing(8)

        mt_header_row = QHBoxLayout()
        mt_header_row.setContentsMargins(0, 0, 0, 0)
        self.lbl_engine_title = QLabel(t("section_mt"))
        self.lbl_engine_title.setObjectName("sectionHeader")
        self.btn_download_model = QPushButton(t("btn_model_hub"))
        self.btn_download_model.setObjectName("secondaryBtn")
        self.btn_download_model.setAccessibleName("Model Yöneticisini Aç")
        self.btn_download_model.setAccessibleDescription("Yeni yapay zeka modelleri indirme ve ekleme penceresini açar.")
        self.btn_download_model.clicked.connect(self._open_mt_downloader)
        mt_header_row.addWidget(self.lbl_engine_title)
        mt_header_row.addStretch()
        mt_header_row.addWidget(self.btn_download_model)
        l_c_mt.addLayout(mt_header_row)

        self.combo_engines = QComboBox()
        self.combo_engines.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo_engines.setAccessibleName("Nöral Çeviri (MT) Motoru")
        self.combo_engines.setAccessibleDescription("Kaynak metni hedef dile çeviren yapay zeka modelini seçer.")
        self.combo_engines.currentIndexChanged.connect(self._on_eng_select)
        self.combo_engines.activated.connect(self._on_eng_activated)
        l_c_mt.addWidget(self.combo_engines)

        self.lbl_engine_info = QLabel("Aktif çeviri motoru bilgisi yükleniyor...")
        self.lbl_engine_info.setObjectName("sub")
        self.lbl_engine_info.setWordWrap(True)
        l_c_mt.addWidget(self.lbl_engine_info)
        self.populate_mt_engines()

        l_models.addWidget(card_mt)
        l_models.addStretch()

        # ── TAB 3: GÖRÜNÜM ─────────────────────────────────────────────
        tab_view = QWidget()
        l_tab_view_root = QVBoxLayout(tab_view)
        l_tab_view_root.setContentsMargins(0, 0, 0, 0)

        scroll_view = QScrollArea()
        scroll_view.setWidgetResizable(True)
        scroll_view.setFrameShape(QFrame.Shape.NoFrame)
        scroll_view.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: #18181B;
                width: 8px;
                margin: 0px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #3F3F46;
                min-height: 20px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #52525B;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        view_content = QWidget()
        l_view = QVBoxLayout(view_content)
        l_view.setContentsMargins(4, 8, 8, 4)
        l_view.setSpacing(10)

        saved_f_size = self.settings.value("font_size", 18, type=int)
        saved_f_op = self.settings.value("opacity", 85, type=int)
        saved_f_fam = self.settings.value("font_family", "Segoe UI", type=str)
        self._current_tr_color = self.settings.value("sub_tr_color", "#FFFFFF", type=str)
        saved_tr_op = self.settings.value("sub_tr_opacity", 100, type=int)
        self._current_prev_color = self.settings.value("sub_prev_color", "#00F5FF", type=str)
        saved_prev_op = self.settings.value("sub_prev_opacity", 60, type=int)
        saved_compact = self.settings.value("compact_mode", False, type=bool)

        # 1. KART: 1. ALTYAZI (AKTİF ÇEVİRİ)
        card_sub1 = QFrame()
        card_sub1.setObjectName("card")
        l_c_sub1 = QVBoxLayout(card_sub1)
        l_c_sub1.setSpacing(10)

        self.lbl_sub_active_title = QLabel(t("section_sub_active", "1. Altyazı (Aktif Çeviri)"))
        self.lbl_sub_active_title.setObjectName("sectionHeader")
        l_c_sub1.addWidget(self.lbl_sub_active_title)

        row_sub1_color = QHBoxLayout()
        row_sub1_color.setSpacing(8)
        self.lbl_sub1_color_tag = QLabel(t("lbl_sub_color", "Renk:"))
        self.lbl_sub1_color_tag.setObjectName("sub")
        row_sub1_color.addWidget(self.lbl_sub1_color_tag)

        self._sub1_color_buttons = {}
        for hex_code, name_tr, name_en in NEON_COLORS:
            btn = QPushButton()
            btn.setFixedSize(30, 24)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip(f"{name_tr} ({hex_code})")
            btn.clicked.connect(lambda _, c=hex_code: self._set_sub1_color(c))
            row_sub1_color.addWidget(btn)
            self._sub1_color_buttons[hex_code] = btn

        self.btn_sub1_custom = QPushButton(t("btn_custom_color", "Özel..."))
        self.btn_sub1_custom.setObjectName("secondaryBtn")
        self.btn_sub1_custom.setFixedHeight(24)
        self.btn_sub1_custom.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_sub1_custom.clicked.connect(self._pick_sub1_custom_color)
        row_sub1_color.addWidget(self.btn_sub1_custom)
        row_sub1_color.addStretch()
        l_c_sub1.addLayout(row_sub1_color)

        vbox_tr_op = QVBoxLayout()
        vbox_tr_op.setSpacing(4)
        self.lbl_tr_op_val = QLabel(f"{t('lbl_sub_opacity', 'Opaklık:')} %{saved_tr_op}")
        self.lbl_tr_op_val.setObjectName("sub")
        self.slider_tr_opacity = QSlider(Qt.Orientation.Horizontal)
        self.slider_tr_opacity.setRange(20, 100)
        self.slider_tr_opacity.setValue(saved_tr_op)
        self.slider_tr_opacity.setAccessibleName("1. Altyazı Metin Opaklığı")
        self.slider_tr_opacity.valueChanged.connect(self._on_style_slider_changed)
        vbox_tr_op.addWidget(self.lbl_tr_op_val)
        vbox_tr_op.addWidget(self.slider_tr_opacity)
        l_c_sub1.addLayout(vbox_tr_op)

        l_view.addWidget(card_sub1)

        # 2. KART: 2. ALTYAZI (ÜSTE KAYAN / ÖNCEKİ)
        card_sub2 = QFrame()
        card_sub2.setObjectName("card")
        l_c_sub2 = QVBoxLayout(card_sub2)
        l_c_sub2.setSpacing(10)

        self.lbl_sub_prev_title = QLabel(t("section_sub_prev", "2. Altyazı (Üste Kayan / Önceki)"))
        self.lbl_sub_prev_title.setObjectName("sectionHeader")
        l_c_sub2.addWidget(self.lbl_sub_prev_title)

        row_sub2_color = QHBoxLayout()
        row_sub2_color.setSpacing(8)
        self.lbl_sub2_color_tag = QLabel(t("lbl_sub_color", "Renk:"))
        self.lbl_sub2_color_tag.setObjectName("sub")
        row_sub2_color.addWidget(self.lbl_sub2_color_tag)

        self._sub2_color_buttons = {}
        for hex_code, name_tr, name_en in NEON_COLORS:
            btn = QPushButton()
            btn.setFixedSize(30, 24)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip(f"{name_tr} ({hex_code})")
            btn.clicked.connect(lambda _, c=hex_code: self._set_sub2_color(c))
            row_sub2_color.addWidget(btn)
            self._sub2_color_buttons[hex_code] = btn

        self.btn_sub2_custom = QPushButton(t("btn_custom_color", "Özel..."))
        self.btn_sub2_custom.setObjectName("secondaryBtn")
        self.btn_sub2_custom.setFixedHeight(24)
        self.btn_sub2_custom.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_sub2_custom.clicked.connect(self._pick_sub2_custom_color)
        row_sub2_color.addWidget(self.btn_sub2_custom)
        row_sub2_color.addStretch()
        l_c_sub2.addLayout(row_sub2_color)

        vbox_prev_op = QVBoxLayout()
        vbox_prev_op.setSpacing(4)
        self.lbl_prev_op_val = QLabel(f"{t('lbl_sub_opacity', 'Opaklık:')} %{saved_prev_op}")
        self.lbl_prev_op_val.setObjectName("sub")
        self.slider_prev_opacity = QSlider(Qt.Orientation.Horizontal)
        self.slider_prev_opacity.setRange(20, 100)
        self.slider_prev_opacity.setValue(saved_prev_op)
        self.slider_prev_opacity.setAccessibleName("2. Altyazı Metin Opaklığı")
        self.slider_prev_opacity.valueChanged.connect(self._on_style_slider_changed)
        vbox_prev_op.addWidget(self.lbl_prev_op_val)
        vbox_prev_op.addWidget(self.slider_prev_opacity)
        l_c_sub2.addLayout(vbox_prev_op)

        l_view.addWidget(card_sub2)

        # 3. KART: PENCERE & TİPOGRAFİ
        card_view = QFrame()
        card_view.setObjectName("card")
        l_cv = QVBoxLayout(card_view)
        l_cv.setSpacing(12)

        self.lbl_view_title = QLabel(t("section_view", "Tipografi & Pencere"))
        self.lbl_view_title.setObjectName("sectionHeader")
        l_cv.addWidget(self.lbl_view_title)

        # Font boyutu
        vbox_size = QVBoxLayout()
        vbox_size.setSpacing(4)
        self.lbl_size_val = QLabel(f"{t('font_size')}: {saved_f_size} px")
        self.lbl_size_val.setObjectName("sub")
        self.slider_font_size = QSlider(Qt.Orientation.Horizontal)
        self.slider_font_size.setRange(14, 34)
        self.slider_font_size.setValue(saved_f_size)
        self.slider_font_size.setAccessibleName("Altyazı Yazı Boyutu")
        self.slider_font_size.setAccessibleDescription("Altyazı metninin piksel boyutunu 14 ile 34 piksel arasında ayarlar.")
        self.slider_font_size.valueChanged.connect(self._on_style_slider_changed)
        vbox_size.addWidget(self.lbl_size_val)
        vbox_size.addWidget(self.slider_font_size)
        l_cv.addLayout(vbox_size)

        # Arka Plan Opaklığı
        vbox_op = QVBoxLayout()
        vbox_op.setSpacing(4)
        self.lbl_op_val = QLabel(f"{t('bg_opacity')}: %{saved_f_op}")
        self.lbl_op_val.setObjectName("sub")
        self.slider_opacity = QSlider(Qt.Orientation.Horizontal)
        self.slider_opacity.setRange(20, 100)
        self.slider_opacity.setValue(saved_f_op)
        self.slider_opacity.setAccessibleName("Altyazı Arka Plan Opaklığı")
        self.slider_opacity.setAccessibleDescription("Altyazı kutusunun arka plan koyuluk oranını yüzde 20 ile yüzde 100 arasında ayarlar.")
        self.slider_opacity.valueChanged.connect(self._on_style_slider_changed)
        vbox_op.addWidget(self.lbl_op_val)
        vbox_op.addWidget(self.slider_opacity)
        l_cv.addLayout(vbox_op)

        # Yazı tipi seçici
        vbox_font = QVBoxLayout()
        vbox_font.setSpacing(4)
        self.lbl_font_header = QLabel(t("font_family"))
        self.lbl_font_header.setObjectName("sub")
        self.combo_fonts = QComboBox()
        self.combo_fonts.setAccessibleName("Altyazı Yazı Tipi Ailesi")
        self.combo_fonts.setAccessibleDescription("Altyazı gösteriminde kullanılacak font ailesini seçer.")
        for f_name in ["Segoe UI", "Inter", "Roboto", "Arial", "Tahoma", "Trebuchet MS", "Consolas"]:
            self.combo_fonts.addItem(f_name)
        idx_f = self.combo_fonts.findText(saved_f_fam)
        if idx_f >= 0:
            self.combo_fonts.setCurrentIndex(idx_f)
        self.combo_fonts.currentTextChanged.connect(self._on_style_slider_changed)
        vbox_font.addWidget(self.lbl_font_header)
        vbox_font.addWidget(self.combo_fonts)
        l_cv.addLayout(vbox_font)

        # Sinematik Oyun Modu Checkbox
        self.chk_compact_overlay = QCheckBox(t("chk_compact_overlay", "🎮 Sinematik Oyun Modu (Üst çubuğu gizle, sadece altyazı)"))
        self.chk_compact_overlay.setAccessibleName("Sinematik Oyun Modu")
        self.chk_compact_overlay.setAccessibleDescription("Altyazı penceresinin üst kontrol ve durum çubuğunu gizleyerek sadece saf altyazı metnini gösterir.")
        self.chk_compact_overlay.setChecked(saved_compact)
        self.chk_compact_overlay.toggled.connect(self._on_style_slider_changed)
        l_cv.addWidget(self.chk_compact_overlay)

        # Açılışta altyazı penceresini gösterme seçeneği (Varsayılan Açık)
        self.chk_overlay_startup = QCheckBox(t("chk_overlay_startup"))
        self.chk_overlay_startup.setAccessibleName(t("chk_overlay_startup"))
        self.chk_overlay_startup.setAccessibleDescription("Uygulama açıldığında masaüstü altyazı çubuğunun hemen görünür olmasını sağlar.")
        saved_auto_show = self.settings.value("show_on_startup", True, type=bool)
        self.chk_overlay_startup.setChecked(saved_auto_show)
        self.chk_overlay_startup.toggled.connect(lambda val: self.settings.setValue("show_on_startup", val))
        l_cv.addWidget(self.chk_overlay_startup)

        l_view.addWidget(card_view)
        l_view.addStretch()

        scroll_view.setWidget(view_content)
        l_tab_view_root.addWidget(scroll_view)

        self._update_color_button_styles()
        if hasattr(self.overlay, "compact_mode_changed"):
            try:
                self.overlay.compact_mode_changed.connect(self._sync_compact_mode)
            except Exception:
                pass

        # ── TAB 4: GELİŞMİŞ (Temiz Kılavuz Kartı) ──────────────────────
        tab_adv = QWidget()
        l_adv = QVBoxLayout(tab_adv)
        l_adv.setContentsMargins(4, 8, 4, 4)
        l_adv.setSpacing(10)

        # Arayüz Dili Kartı (UI Language)
        card_lang_ui = QFrame()
        card_lang_ui.setObjectName("card")
        l_c_lang = QVBoxLayout(card_lang_ui)
        l_c_lang.setSpacing(6)

        self.lbl_ui_lang_header = QLabel(t("section_ui_lang"))
        self.lbl_ui_lang_header.setObjectName("sectionHeader")
        l_c_lang.addWidget(self.lbl_ui_lang_header)

        self.lbl_ui_lang_sub = QLabel(t("sub_ui_lang"))
        self.lbl_ui_lang_sub.setObjectName("sub")
        l_c_lang.addWidget(self.lbl_ui_lang_sub)

        self.combo_ui_lang = QComboBox()
        self.combo_ui_lang.setAccessibleName(t("section_ui_lang"))
        self.combo_ui_lang.setAccessibleDescription(t("sub_ui_lang"))
        for code, label in SUPPORTED_UI_LANGUAGES.items():
            self.combo_ui_lang.addItem(label, code)

        current_ui_code = get_ui_language()
        for i in range(self.combo_ui_lang.count()):
            if self.combo_ui_lang.itemData(i) == current_ui_code:
                self.combo_ui_lang.setCurrentIndex(i)
                break

        self.combo_ui_lang.currentIndexChanged.connect(self._on_ui_lang_select)
        l_c_lang.addWidget(self.combo_ui_lang)
        l_adv.addWidget(card_lang_ui)

        # Kısayollar Kartı
        hk_card = QFrame()
        hk_card.setObjectName("card")
        l_hk = QVBoxLayout(hk_card)
        l_hk.setSpacing(10)

        self.lbl_hk_title = QLabel(t("section_hotkeys"))
        self.lbl_hk_title.setObjectName("sectionHeader")
        l_hk.addWidget(self.lbl_hk_title)

        self.chk_hotkeys = QCheckBox(t("chk_hotkeys"))
        self.chk_hotkeys.setAccessibleName("Global Kısayolları Aç veya Kapat")
        self.chk_hotkeys.setAccessibleDescription("Ctrl+Alt+H, Ctrl+Alt+P ve Ctrl+Alt+L klavye kısayollarını etkinleştirir veya devre dışı bırakır.")
        self.chk_hotkeys.setChecked(True)
        self.chk_hotkeys.toggled.connect(self._on_hotkeys_toggled)
        l_hk.addWidget(self.chk_hotkeys)

        grid_hk = QGridLayout()
        grid_hk.setHorizontalSpacing(10)
        grid_hk.setVerticalSpacing(6)

        shortcuts = [
            ("Ctrl + Alt + H", "hk_overlay_toggle"),
            ("Ctrl + Alt + P", "hk_pipeline_toggle"),
            ("Ctrl + Alt + L / Shift+L", "hk_lock_toggle"),
        ]
        self.lbl_hk_descs = []
        for row, (key_combo, key_id) in enumerate(shortcuts):
            lbl_key = QLabel(key_combo)
            lbl_key.setStyleSheet("""
                background-color: #242429;
                color: #EDEDED;
                font-family: Consolas, 'Courier New', monospace;
                font-weight: 500;
                font-size: 11px;
                padding: 4px 8px;
                border-radius: 5px;
                border: none;
            """)
            lbl_desc = QLabel(t(key_id))
            lbl_desc.setStyleSheet("color: #71717A; font-size: 11px; background: transparent;")
            self.lbl_hk_descs.append((lbl_desc, key_id))
            grid_hk.addWidget(lbl_key, row, 0)
            grid_hk.addWidget(lbl_desc, row, 1)

        l_hk.addLayout(grid_hk)
        l_adv.addWidget(hk_card)

        # Araçlar Kartı
        tools_card = QFrame()
        tools_card.setObjectName("card")
        l_tools = QVBoxLayout(tools_card)
        l_tools.setSpacing(8)

        self.lbl_tools_title = QLabel(t("section_tools"))
        self.lbl_tools_title.setObjectName("sectionHeader")
        l_tools.addWidget(self.lbl_tools_title)

        tools_btn_row = QHBoxLayout()
        tools_btn_row.setSpacing(10)

        self.btn_history = QPushButton(t("btn_save_subs"))
        self.btn_history.setObjectName("secondaryBtn")
        self.btn_history.setAccessibleName("Altyazı Geçmişi ve SRT Dışa Aktarma")
        self.btn_history.setAccessibleDescription("Geçmişte çevrilen altyazıları görüntüler ve SRT dosyası olarak kaydetmenizi sağlar.")
        self.btn_history.clicked.connect(self._open_history_dialog)
        tools_btn_row.addWidget(self.btn_history)

        self.btn_check_update = QPushButton(t("btn_check_update"))
        self.btn_check_update.setObjectName("secondaryBtn")
        self.btn_check_update.setAccessibleName("GitHub Güncellemelerini Denetle")
        self.btn_check_update.setAccessibleDescription("GitHub sunucularından yeni bir kararlı sürüm olup olmadığını denetler.")
        self.btn_check_update.clicked.connect(self._check_updates_action)
        tools_btn_row.addWidget(self.btn_check_update)

        l_tools.addLayout(tools_btn_row)

        self.lbl_update_status = QLabel("")
        self.lbl_update_status.setStyleSheet("color: #71717A; font-size: 11px; padding-left: 2px; background: transparent;")
        l_tools.addWidget(self.lbl_update_status)

        l_adv.addWidget(tools_card)

        # Donanım Kartı
        hw_card = QFrame()
        hw_card.setObjectName("card")
        l_hw = QVBoxLayout(hw_card)
        l_hw.setSpacing(4)
        self.lbl_hw_title = QLabel(t("section_hw_stats"))
        self.lbl_hw_title.setObjectName("sectionHeader")
        l_hw.addWidget(self.lbl_hw_title)

        self.lbl_hardware_stats = QLabel(t("hw_reading_stats"))
        self.lbl_hardware_stats.setStyleSheet("color: #71717A; font-size: 11px; background: transparent;")
        self.lbl_hardware_stats.setWordWrap(True)
        l_hw.addWidget(self.lbl_hardware_stats)
        l_adv.addWidget(hw_card)

        l_adv.addStretch()

        # ── Sekmeleri Ekle ─────────────────────────────────────────────
        self.tabs.addTab(tab_basic, t("tab_basic"))
        self.tabs.addTab(tab_models, t("tab_models"))
        self.tabs.addTab(tab_view, t("tab_view"))
        self.tabs.addTab(tab_adv, t("tab_adv"))

        main_layout.addWidget(self.tabs)

        # ── 3. Alt Eylem Çubuğu (Bottom Action Bar) ────────────────────
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_overlay = QPushButton(t("btn_overlay", "Altyazı Penceresi"))
        self.btn_overlay.setObjectName("secondaryBtn")
        self.btn_overlay.setAccessibleName("Altyazı Penceresini Göster veya Gizle")
        self.btn_overlay.setAccessibleDescription("Masaüstündeki şeffaf altyazı penceresinin görünürlüğünü açar veya kapatır.")
        self.btn_overlay.clicked.connect(self._toggle_overlay)

        # U2/Acil Durum: Kilitli modda iken Control Panel üzerinden tek tıkla kilidi açma butonu
        self.btn_unlock_overlay = QPushButton(t("btn_unlock_overlay", "🔓 Kilidi Aç (Ctrl+Alt+L)"))
        self.btn_unlock_overlay.setObjectName("unlockBtn")
        self.btn_unlock_overlay.setStyleSheet("""
            QPushButton#unlockBtn {
                background-color: #DC2626;
                color: #FFFFFF;
                font-weight: bold;
                border-radius: 6px;
                padding: 6px 12px;
                border: 1px solid rgba(255, 255, 255, 0.35);
            }
            QPushButton#unlockBtn:hover {
                background-color: #EF4444;
            }
        """)
        self.btn_unlock_overlay.setToolTip("Altyazı penceresinin tıklama geçirgenliğini kaldırır ve taşınabilir hale getirir.")
        self.btn_unlock_overlay.setVisible(getattr(self.overlay, "_is_locked", False))
        self.btn_unlock_overlay.clicked.connect(self.overlay.toggle_lock_click_through)

        self.btn_toggle = QPushButton(t("btn_start"))
        self.btn_toggle.setObjectName("primaryBtn")
        self.btn_toggle.setProperty("state", "stopped")
        self.btn_toggle.setAccessibleName("Canlı Çeviriyi Başlat veya Durdur")
        self.btn_toggle.setAccessibleDescription("Seçili ses cihazından anlık konuşma tanıma ve çeviri akışını başlatır veya durdurur.")
        self.btn_toggle.clicked.connect(self._toggle_stream)

        btn_layout.addWidget(self.btn_overlay, 2)
        btn_layout.addWidget(self.btn_unlock_overlay, 2)
        btn_layout.addWidget(self.btn_toggle, 3)
        main_layout.addLayout(btn_layout)

        self.hw_timer = QTimer(self)
        self.hw_timer.timeout.connect(self._update_hardware_stats)
        self.hw_timer.start(2500)
        QTimer.singleShot(500, self._update_hardware_stats)

        self.setLayout(main_layout)
        self._apply_ui_language()

    def _on_ui_lang_select(self, idx: int):
        lang_code = self.combo_ui_lang.itemData(idx)
        if not lang_code:
            return
        set_ui_language(lang_code)
        if hasattr(self, "settings"):
            self.settings.setValue("ui_language", lang_code)
        self._apply_ui_language()

    def _apply_ui_language(self):
        self.setWindowTitle(t("control_panel_title"))
        if hasattr(self, "btn_tour_guide"):
            self.btn_tour_guide.setText(t("btn_tour_guide", "💡 Rehber"))
        if hasattr(self, "tabs"):
            self.tabs.setTabText(0, t("tab_basic"))
            self.tabs.setTabText(1, t("tab_models"))
            self.tabs.setTabText(2, t("tab_view"))
            self.tabs.setTabText(3, t("tab_adv"))

        if hasattr(self, "lbl_dev_header"):
            self.lbl_dev_header.setText(t("section_audio"))
        if hasattr(self, "lbl_dev_sub"):
            self.lbl_dev_sub.setText(t("sub_audio"))
        if hasattr(self, "lbl_vu"):
            self.lbl_vu.setText(t("lbl_input_signal"))
        if hasattr(self, "lbl_vad_profile"):
            self.lbl_vad_profile.setText(t("lbl_vad_profile", "Ses Algılama Modu:"))
        if hasattr(self, "combo_vad_profile"):
            cur_key = self.combo_vad_profile.currentData() or "music_anime"
            self.combo_vad_profile.blockSignals(True)
            self.combo_vad_profile.setItemText(0, t("vad_profile_music_anime"))
            self.combo_vad_profile.setItemText(1, t("vad_profile_gaming"))
            self.combo_vad_profile.blockSignals(False)
            self._update_vad_desc(cur_key)
        if hasattr(self, "chk_music_mode"):
            self.chk_music_mode.setText(t("chk_music_mode", "🎵 Deneysel: Müzik / Şarkı Modu"))
            self.chk_music_mode.setToolTip(t("chk_music_mode_tooltip", "Şarkılar ve müzik videolarındaki sözleri kesintisiz yakalamak için VAD kilidini kaldırır ve akıllı 4s pencereleme uygular."))
        if hasattr(self, "chk_vocal_eq"):
            self.chk_vocal_eq.setText(t("chk_vocal_eq", "🎚️ Vokal EQ Parlatma (Bas Kesme & Netlik)"))
            self.chk_vocal_eq.setToolTip(t("chk_vocal_eq_tooltip", "Bateri ve bas enstrümanları kısıp şarkıcının sesini öne çıkarır (0ms gecikme)."))
        if hasattr(self, "chk_text_stitch"):
            self.chk_text_stitch.setText(t("chk_text_stitch", "🧵 Akıllı Metin Dikişi (Hece & Kelime Birleştirici)"))
            self.chk_text_stitch.setToolTip(t("chk_text_stitch_tooltip", "Örtüşen ses bloklarındaki ardışık kelimeleri birleştirir; altyazıda kelime tekrarını ve hece kopmalarını önler."))
        if hasattr(self, "chk_beam_search"):
            self.chk_beam_search.setText(t("chk_beam_search", "🎯 Parakeet Beam Search (Genişletilmiş Arama - 4 Yol)"))
            self.chk_beam_search.setToolTip(t("chk_beam_search_tooltip", "Modelin en güçlü 4 olası kelime yolunu yarıştırarak hızlı şarkı ve kafiyelerde doğruluk oranını artırır."))
        if hasattr(self, "lbl_lang_header"):
            self.lbl_lang_header.setText(t("section_lang"))
        if hasattr(self, "lbl_lang_sub"):
            self.lbl_lang_sub.setText(t("sub_lang"))
        if hasattr(self, "lbl_stt_title"):
            self.lbl_stt_title.setText(t("section_stt"))
        if hasattr(self, "btn_download_stt"):
            self.btn_download_stt.setText(t("btn_model_hub"))
        if hasattr(self, "lbl_engine_title"):
            self.lbl_engine_title.setText(t("section_mt"))
        if hasattr(self, "btn_download_model"):
            self.btn_download_model.setText(t("btn_model_hub"))
        if hasattr(self, "_mt_dlg") and self._mt_dlg is not None:
            try:
                self._mt_dlg.close()
                self._mt_dlg.deleteLater()
            except Exception:
                pass
            self._mt_dlg = None
        if hasattr(self, "_stt_dlg") and self._stt_dlg is not None:
            try:
                self._stt_dlg.close()
                self._stt_dlg.deleteLater()
            except Exception:
                pass
            self._stt_dlg = None
        if hasattr(self, "lbl_view_title"):
            self.lbl_view_title.setText(t("section_view", "Tipografi & Pencere"))
        if hasattr(self, "lbl_sub_active_title"):
            self.lbl_sub_active_title.setText(t("section_sub_active", "1. Altyazı (Aktif Çeviri)"))
        if hasattr(self, "lbl_sub1_color_tag"):
            self.lbl_sub1_color_tag.setText(t("lbl_sub_color", "Renk:"))
        if hasattr(self, "btn_sub1_custom"):
            self.btn_sub1_custom.setText(t("btn_custom_color", "Özel..."))
        if hasattr(self, "lbl_tr_op_val") and hasattr(self, "slider_tr_opacity"):
            self.lbl_tr_op_val.setText(f"{t('lbl_sub_opacity', 'Opaklık:')} %{self.slider_tr_opacity.value()}")
        if hasattr(self, "lbl_sub_prev_title"):
            self.lbl_sub_prev_title.setText(t("section_sub_prev", "2. Altyazı (Üste Kayan / Önceki)"))
        if hasattr(self, "lbl_sub2_color_tag"):
            self.lbl_sub2_color_tag.setText(t("lbl_sub_color", "Renk:"))
        if hasattr(self, "btn_sub2_custom"):
            self.btn_sub2_custom.setText(t("btn_custom_color", "Özel..."))
        if hasattr(self, "lbl_prev_op_val") and hasattr(self, "slider_prev_opacity"):
            self.lbl_prev_op_val.setText(f"{t('lbl_sub_opacity', 'Opaklık:')} %{self.slider_prev_opacity.value()}")
        if hasattr(self, "chk_compact_overlay"):
            self.chk_compact_overlay.setText(t("chk_compact_overlay", "🎮 Sinematik Oyun Modu (Üst çubuğu gizle, sadece altyazı)"))
        if hasattr(self, "lbl_font_header"):
            self.lbl_font_header.setText(t("font_family"))
        if hasattr(self, "lbl_size_val") and hasattr(self, "slider_font_size"):
            self.lbl_size_val.setText(f"{t('font_size')}: {self.slider_font_size.value()} px")
        if hasattr(self, "lbl_op_val") and hasattr(self, "slider_opacity"):
            self.lbl_op_val.setText(f"{t('bg_opacity')}: %{self.slider_opacity.value()}")
        if hasattr(self, "chk_overlay_startup"):
            self.chk_overlay_startup.setText(t("chk_overlay_startup"))
        if hasattr(self, "lbl_ui_lang_header"):
            self.lbl_ui_lang_header.setText(t("section_ui_lang"))
        if hasattr(self, "lbl_ui_lang_sub"):
            self.lbl_ui_lang_sub.setText(t("sub_ui_lang"))
        if hasattr(self, "lbl_hk_title"):
            self.lbl_hk_title.setText(t("section_hotkeys"))
        if hasattr(self, "chk_hotkeys"):
            self.chk_hotkeys.setText(t("chk_hotkeys"))
        if hasattr(self, "lbl_hk_descs"):
            for lbl, key_id in self.lbl_hk_descs:
                lbl.setText(t(key_id))
        if hasattr(self, "lbl_tools_title"):
            self.lbl_tools_title.setText(t("section_tools"))
        if hasattr(self, "btn_history"):
            self.btn_history.setText(t("btn_save_subs"))
        if hasattr(self, "btn_check_update"):
            self.btn_check_update.setText(t("btn_check_update"))
        if hasattr(self, "lbl_hw_title"):
            self.lbl_hw_title.setText(t("section_hw_stats"))
        if hasattr(self, "btn_overlay"):
            self.btn_overlay.setText(t("btn_overlay", "Altyazı Penceresi"))
        if hasattr(self, "btn_unlock_overlay"):
            self.btn_unlock_overlay.setText(t("btn_unlock_overlay", "🔓 Kilidi Aç (Ctrl+Alt+L)"))
        if hasattr(self, "btn_toggle"):
            self.btn_toggle.setText(t("btn_stop") if self.is_active else t("btn_start"))
        if hasattr(self, "lbl_header_status"):
            self.lbl_header_status.setText(t("status_translating") if self.is_active else t("status_ready"))

        # Modellerin ve overlay'in anlık güncellenmesi
        if hasattr(self, "combo_stt"):
            self.populate_stt_engines()
        if hasattr(self, "combo_engines"):
            self.populate_mt_engines()
        if hasattr(self, "overlay") and hasattr(self.overlay, "retranslate_ui"):
            self.overlay.retranslate_ui()

    def _update_hardware_stats(self):
        """Gerçek zamanlı VRAM ve RAM kullanımını sıfır harici paketle Windows kernel ve Linux /proc/NVML'den okur."""
        try:
            import ctypes, sys, os
            ram_used_gb = 0.0
            ram_total_gb = 0.0
            ram_pct = 0

            # 1. Sistem RAM (Windows & Linux)
            if sys.platform == "win32":
                class MEMORYSTATUSEX(ctypes.Structure):
                    _fields_ = [
                        ('dwLength', ctypes.c_ulong),
                        ('dwMemoryLoad', ctypes.c_ulong),
                        ('ullTotalPhys', ctypes.c_ulonglong),
                        ('ullAvailPhys', ctypes.c_ulonglong),
                        ('ullTotalPageFile', ctypes.c_ulonglong),
                        ('ullAvailPageFile', ctypes.c_ulonglong),
                        ('ullTotalVirtual', ctypes.c_ulonglong),
                        ('ullAvailVirtual', ctypes.c_ulonglong),
                        ('sullAvailExtendedVirtual', ctypes.c_ulonglong),
                    ]
                stat = MEMORYSTATUSEX()
                stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
                ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
                ram_used_gb = (stat.ullTotalPhys - stat.ullAvailPhys) / (1024**3)
                ram_total_gb = stat.ullTotalPhys / (1024**3)
                ram_pct = stat.dwMemoryLoad
            else:
                if os.path.exists("/proc/meminfo"):
                    mem = {}
                    with open("/proc/meminfo", "r") as f:
                        for line in f:
                            parts = line.split(":")
                            if len(parts) == 2:
                                mem[parts[0].strip()] = int(parts[1].split()[0])
                    total_kb = mem.get("MemTotal", 0)
                    avail_kb = mem.get("MemAvailable", 0)
                    used_kb = total_kb - avail_kb
                    ram_total_gb = total_kb / (1024**2)
                    ram_used_gb = used_kb / (1024**2)
                    ram_pct = int((used_kb / total_kb) * 100) if total_kb > 0 else 0

            # 2. GPU VRAM (NVIDIA NVML - Sıfır Ekstra Yük)
            vram_str = "VRAM: N/A"
            try:
                if not hasattr(self, "_nvml_ctx"):
                    self._nvml_ctx = None
                    if sys.platform == "win32":
                        _lib = ctypes.windll.LoadLibrary('nvml.dll')
                    else:
                        _lib = ctypes.CDLL('libnvidia-ml.so.1')
                    _lib.nvmlInit_v2()
                    _h = ctypes.c_void_p()
                    _lib.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(_h))
                    self._nvml_ctx = (_lib, _h)

                if self._nvml_ctx:
                    _lib, _h = self._nvml_ctx
                    class Memory(ctypes.Structure):
                        _fields_ = [('total', ctypes.c_ulonglong), ('free', ctypes.c_ulonglong), ('used', ctypes.c_ulonglong)]
                    mem = Memory()
                    _lib.nvmlDeviceGetMemoryInfo(_h, ctypes.byref(mem))
                    v_used = mem.used / (1024**3)
                    v_total = mem.total / (1024**3)
                    vram_str = f"GPU VRAM: {v_used:.2f} / {v_total:.1f} GB"
            except Exception:
                pass

            self.lbl_hardware_stats.setText(f"{vram_str}  •  RAM: {ram_used_gb:.1f} / {ram_total_gb:.1f} GB (%{ram_pct})")
        except Exception:
            pass

    def populate_devices(self, devices: List[Dict[str, Any]]):
        """Aygıt listesini doldurur (U9: Benzersiz Aygıt ID/Index ile güvenli seçim)."""
        self.combo_devices.blockSignals(True)
        self.combo_devices.clear()
        self.combo_devices.addItem("Varsayılan Sistem Sesi (Loopback)", "")
        for idx, dev in enumerate(devices):
            dev_id = dev.get("id", dev.get("index", dev.get("name", idx)))
            self.combo_devices.addItem(f"{dev['name']}", dev_id)
        self.combo_devices.blockSignals(False)

    def _on_dev_select(self, idx: int):
        dev_id = self.combo_devices.currentData()
        self.on_device_changed.emit(dev_id or "")

    def _update_vad_desc(self, profile_key: str):
        if not hasattr(self, "lbl_vad_desc"):
            return
        if profile_key == "gaming":
            self.lbl_vad_desc.setText(t("vad_desc_gaming"))
        else:
            self.lbl_vad_desc.setText(t("vad_desc_music_anime"))

    def _on_vad_profile_select(self, idx: int):
        key = str(self.combo_vad_profile.currentData() or "music_anime")
        if hasattr(self, "settings"):
            self.settings.setValue("vad_profile", key)
        self._update_vad_desc(key)
        self.on_vad_profile_changed.emit(key)

    def _on_music_mode_toggled(self, checked: bool):
        """Deneysel Müzik / Şarkı modu kutucuğu değiştiğinde ayarları kaydeder ve sinyali yayar."""
        if hasattr(self, "settings"):
            self.settings.setValue("music_mode", bool(checked))
        self.on_music_mode_toggled.emit(bool(checked))

    def _on_vocal_eq_toggled(self, checked: bool):
        """Vokal EQ Parlatma kutucuğu değiştiğinde ayarları kaydeder ve sinyali yayar."""
        if hasattr(self, "settings"):
            self.settings.setValue("vocal_eq_enabled", bool(checked))
        self.on_vocal_eq_toggled.emit(bool(checked))

    def _on_text_stitch_toggled(self, checked: bool):
        """Akıllı Metin Dikişi kutucuğu değiştiğinde ayarları kaydeder ve sinyali yayar."""
        if hasattr(self, "settings"):
            self.settings.setValue("text_stitch_enabled", bool(checked))
        self.on_text_stitch_toggled.emit(bool(checked))

    def _on_beam_search_toggled(self, checked: bool):
        """Parakeet Beam Search kutucuğu değiştiğinde ayarları kaydeder ve sinyali yayar."""
        if hasattr(self, "settings"):
            self.settings.setValue("beam_search_enabled", bool(checked))
        self.on_beam_search_toggled.emit(bool(checked))

    def populate_stt_engines(self, select_id: Optional[str] = None):
        """Diskteki tüm kurulu STT modellerini dinamik olarak combobox'a doldurur."""
        self.combo_stt.blockSignals(True)
        self.combo_stt.clear()

        installed_stt = []
        try:
            from groundear.core.model_manager import get_installed_local_models, get_model_display_name
            installed_stt = get_installed_local_models().get("stt", [])
            for m_id in installed_stt:
                disp_name = get_model_display_name(m_id)
                self.combo_stt.addItem(disp_name, m_id)
        except Exception:
            pass

        # Kullanıcı isteği: Listenin en altına indirme/ekleme satırı koy
        if installed_stt:
            self.combo_stt.addItem(t("btn_add_stt_model"), "__add_stt__")
        else:
            self.combo_stt.addItem(t("no_stt_models_item"), "__add_stt__")

        # Seçim yap
        target = select_id or ""
        if not target and hasattr(self, "settings"):
            target = self.settings.value("stt_engine", "", type=str)
        if not target:
            target = self.config.get("stt", {}).get("engine", "")

        selected_idx = 0
        if target:
            for i in range(self.combo_stt.count()):
                if self.combo_stt.itemData(i) == target:
                    selected_idx = i
                    break

        self.combo_stt.setCurrentIndex(selected_idx)
        self.combo_stt.blockSignals(False)
        self._on_stt_select(selected_idx)

    def _on_stt_select(self, idx: int):
        data = self.combo_stt.currentData()
        if not data or data == "__add_stt__":
            self.lbl_stt_info.setText(t("stt_no_model_selected"))
            return

        data_str = str(data)
        if hasattr(self, "settings"):
            self.settings.setValue("stt_engine", data_str)

        if "paraformer" in data_str:
            self.lbl_stt_info.setText(t("stt_desc_paraformer"))
        elif "firered" in data_str:
            self.lbl_stt_info.setText(t("stt_desc_firered"))
        elif "sensevoice" in data_str:
            self.lbl_stt_info.setText(t("stt_desc_sensevoice"))
        elif "whisper" in data_str:
            self.lbl_stt_info.setText(t("stt_desc_whisper"))
        elif "parakeet" in data_str and "gpu" in data_str:
            self.lbl_stt_info.setText(t("stt_desc_parakeet_gpu"))
        elif "parakeet" in data_str:
            self.lbl_stt_info.setText(t("stt_desc_parakeet_cpu"))
        else:
            self.lbl_stt_info.setText(t("stt_desc_active", engine=data_str))

        self.on_stt_changed.emit(data_str)

    def _on_stt_activated(self, idx: int):
        data = self.combo_stt.itemData(idx)
        if data == "__add_stt__":
            # Kullanıcı bizzat açılır menüden indirme/ekleme seçeneğine tıkladı
            self._open_stt_downloader()
            if self.combo_stt.count() > 1:
                self.combo_stt.blockSignals(True)
                prev_id = self.settings.value("stt_engine", "", type=str)
                restored = False
                for i in range(self.combo_stt.count() - 1):
                    if self.combo_stt.itemData(i) == prev_id and prev_id != "__add_stt__":
                        self.combo_stt.setCurrentIndex(i)
                        restored = True
                        break
                if not restored:
                    self.combo_stt.setCurrentIndex(0)
                self.combo_stt.blockSignals(False)

    def _on_lang_select(self, idx: int):
        src = self.combo_src_lang.currentData() or "zh"
        tgt = self.combo_tgt_lang.currentData() or "tr"
        if hasattr(self, "settings"):
            self.settings.setValue("source_lang", src)
            self.settings.setValue("target_lang", tgt)
        if hasattr(self.overlay, "set_language_badge"):
            self.overlay.set_language_badge(src, tgt)
        self.on_language_changed.emit(src, tgt)


    def populate_mt_engines(self, select_id: Optional[str] = None):
        """Diskteki tüm modelleri ve Ollama modellerini dinamik olarak combobox'a doldurur."""
        self.combo_engines.blockSignals(True)
        self.combo_engines.clear()

        has_any_model = False

        # 1. Diskten taranan tüm yerel modeller (DİNAMİK)
        try:
            from groundear.core.model_manager import get_installed_local_models, get_model_display_name
            local_mt = get_installed_local_models().get("mt", [])
            for m_id in local_mt:
                disp_name = get_model_display_name(m_id)
                self.combo_engines.addItem(disp_name, m_id)
                has_any_model = True
        except Exception:
            pass

        # 2. Cihazdaki Ollama Modelleri (DİNAMİK)
        try:
            from groundear.core.model_manager import get_installed_ollama_models
            ollama_models = get_installed_ollama_models()
            for om in ollama_models:
                self.combo_engines.addItem(f"Ollama: {om} {t('ollama_local_tag')}", f"ollama:{om}")
                has_any_model = True
        except Exception:
            pass

        # 3. Harici API (OpenAI / DeepSeek / LM Studio)
        custom_cfg = self.config.get("custom_llm", {})
        if custom_cfg.get("api_key") or custom_cfg.get("provider") in ("openai_compatible", "lmstudio"):
            c_name = custom_cfg.get("model_name", "Custom-API")
            self.combo_engines.addItem(f"{t('external_api_prefix')}: {c_name}", "custom_api")
            has_any_model = True

        # Kullanıcı isteği: Listenin en altına indirme/ekleme satırı koy
        if has_any_model:
            self.combo_engines.addItem(t("btn_add_mt_model"), "__add_mt__")
        else:
            self.combo_engines.addItem(t("no_mt_models_item"), "__add_mt__")

        # Seçim yap (U1, U8 & U10: QSettings, tam eşleşme ve anında açıklama senkronizasyonu)
        target = select_id or ""
        if not target and hasattr(self, "settings"):
            target = self.settings.value("mt_engine", "", type=str)
        if not target:
            target = self.config.get("translation", {}).get("engine", "")

        selected_idx = 0
        if target:
            for i in range(self.combo_engines.count()):
                item_data = str(self.combo_engines.itemData(i))
                if item_data == target:
                    selected_idx = i
                    break

        self.combo_engines.setCurrentIndex(selected_idx)
        self.combo_engines.blockSignals(False)
        self._on_eng_select(selected_idx)

    def _open_stt_downloader(self):
        """Sadece Ses Tanıma (STT) modellerini içeren 1x3 bağımsız pencereyi açar."""
        try:
            from groundear.ui.model_downloader import STTDownloaderDialog
            if hasattr(self, "_stt_dlg") and self._stt_dlg is not None:
                try:
                    self._stt_dlg.close()
                    self._stt_dlg.deleteLater()
                except Exception:
                    pass
                self._stt_dlg = None
            self._stt_dlg = STTDownloaderDialog(self)
            self._stt_dlg.model_installed_signal.connect(lambda m_id: self.populate_stt_engines(select_id=m_id))
            self._stt_dlg.show()
            self._stt_dlg.activateWindow()
            self._stt_dlg.raise_()
        except Exception as e:
            print(f"[STTDownloader] Açma hatası: {e}")

    def _open_mt_downloader(self):
        """Sadece Çeviri (MT) modellerini içeren 1x4 bağımsız pencereyi açar."""
        try:
            from groundear.ui.model_downloader import MTDownloaderDialog
            if hasattr(self, "_mt_dlg") and self._mt_dlg is not None:
                try:
                    self._mt_dlg.close()
                    self._mt_dlg.deleteLater()
                except Exception:
                    pass
                self._mt_dlg = None
            self._mt_dlg = MTDownloaderDialog(self)
            self._mt_dlg.model_installed_signal.connect(lambda m_id: self.populate_mt_engines(select_id=m_id))
            self._mt_dlg.show()
            self._mt_dlg.activateWindow()
            self._mt_dlg.raise_()
        except Exception as e:
            print(f"[MTDownloader] Açma hatası: {e}")

    def _open_model_downloader(self, category: str = "mt"):
        """Geriye dönük uyumluluk: Uygun bağımsız pop-up'ı açar."""
        if category == "stt":
            self._open_stt_downloader()
        else:
            self._open_mt_downloader()

    def _on_eng_select(self, idx: int):
        data = self.combo_engines.currentData()
        if not data or data == "__add_mt__":
            self.lbl_engine_info.setText(t("mt_no_model_selected"))
            return

        data_str = str(data)
        if hasattr(self, "settings"):
            self.settings.setValue("mt_engine", data_str)
        if data_str.startswith("ollama:"):
            m_name = data_str.split("ollama:", 1)[1]
            self.lbl_engine_info.setText(t("mt_desc_ollama", name=m_name))
        elif "madlad" in data_str:
            self.lbl_engine_info.setText(t("mt_desc_madlad"))
        elif "1.3b" in data_str:
            self.lbl_engine_info.setText(t("mt_desc_nllb_1_3b"))
        elif "3.3b" in data_str:
            self.lbl_engine_info.setText(t("mt_desc_nllb_3_3b"))
        elif "custom_api" in data_str:
            self.lbl_engine_info.setText(t("mt_desc_custom_api"))
        elif "600m" in data_str:
            self.lbl_engine_info.setText(t("mt_desc_nllb_600m"))
        elif "qwen" in data_str:
            self.lbl_engine_info.setText(t("mt_desc_qwen", engine=data_str))
        else:
            self.lbl_engine_info.setText(t("mt_desc_active", engine=data_str))
        self.on_engine_changed.emit(data_str)

    def _on_eng_activated(self, idx: int):
        data = self.combo_engines.itemData(idx)
        if data == "__add_mt__":
            # Kullanıcı bizzat açılır menüden indirme/ekleme seçeneğine tıkladı
            self._open_mt_downloader()
            if self.combo_engines.count() > 1:
                self.combo_engines.blockSignals(True)
                prev_id = self.settings.value("mt_engine", "", type=str)
                restored = False
                for i in range(self.combo_engines.count() - 1):
                    if self.combo_engines.itemData(i) == prev_id and prev_id != "__add_mt__":
                        self.combo_engines.setCurrentIndex(i)
                        restored = True
                        break
                if not restored:
                    self.combo_engines.setCurrentIndex(0)
                self.combo_engines.blockSignals(False)

    def _toggle_stream(self):
        if not self.is_active:
            # Başlatmadan önce modellerin kurulu olduğunu doğrula
            stt_sel = self.combo_stt.currentData() if hasattr(self, "combo_stt") else None
            eng_sel = self.combo_engines.currentData() if hasattr(self, "combo_engines") else None
            missing = False
            if not stt_sel or stt_sel == "__add_stt__":
                missing = True
            elif not eng_sel or eng_sel == "__add_mt__":
                missing = True
            else:
                try:
                    from groundear.core.model_manager import get_installed_local_models
                    installed = get_installed_local_models()
                    if not installed.get("stt") or not installed.get("mt"):
                        missing = True
                except Exception:
                    pass

            if missing:
                # Modeller henüz inmemiş: Hata yerine Modeller sekmesine geçip indiriciyi aç
                self.tabs.setCurrentIndex(1)
                self.set_engine_status("busy", "Lütfen önce model indirin")
                self._open_model_downloader("stt" if not (stt_sel and stt_sel != "__add_stt__") else "mt")
                return

        self.is_active = not self.is_active
        if self.is_active:
            self.btn_toggle.setText(t("btn_stop"))
            self.btn_toggle.setAccessibleName(t("btn_stop"))
            self.btn_toggle.setProperty("state", "running")
            self.set_engine_status("active", t("status_translating"))
            play_accessibility_cue("start")
            # Canlı çeviri başladığında altyazı penceresi kapalıysa otomatik aç
            if hasattr(self, "overlay") and self.overlay is not None:
                if not self.overlay.isVisible():
                    self.overlay.show()
                    self.overlay.raise_()
        else:
            self.btn_toggle.setText(t("btn_start"))
            self.btn_toggle.setAccessibleName(t("btn_start"))
            self.btn_toggle.setProperty("state", "stopped")
            self.audio_bar.setValue(0)
            if hasattr(self, "lbl_vu_pct"):
                self.lbl_vu_pct.setText("0%")
            self.set_engine_status("ready", t("status_ready"))
            play_accessibility_cue("stop")
        self.btn_toggle.style().unpolish(self.btn_toggle)
        self.btn_toggle.style().polish(self.btn_toggle)

        self.on_toggle_pipeline.emit(self.is_active)

    def _toggle_overlay(self):
        if self.overlay.isVisible():
            self.overlay.hide()
            play_accessibility_cue("stop")
        else:
            self.overlay.show()
            self.overlay.raise_()
            play_accessibility_cue("start")

    def _on_overlay_lock_changed(self, is_locked: bool):
        """Altyazı kilitlendiğinde kontrol masasında acil kilit açma butonunu gösterir/gizler."""
        if hasattr(self, "btn_unlock_overlay"):
            self.btn_unlock_overlay.setVisible(is_locked)

    def _set_audio_level(self, level_pct: int):
        val = min(100, max(0, level_pct))
        self.audio_bar.setValue(val)
        if hasattr(self, "lbl_vu_pct"):
            self.lbl_vu_pct.setText(f"{val}%")

    def update_audio_level(self, level_pct: int):
        self.update_level_signal.emit(level_pct)

    def _update_color_button_styles(self):
        cur_c1 = getattr(self, "_current_tr_color", "#FFFFFF").upper()
        for hex_c, btn in getattr(self, "_sub1_color_buttons", {}).items():
            is_active = (hex_c.upper() == cur_c1)
            border = "2px solid #FFFFFF" if is_active else "1px solid rgba(255, 255, 255, 0.25)"
            btn.setStyleSheet(f"background-color: {hex_c}; border-radius: 6px; border: {border};")
        if hasattr(self, "btn_sub1_custom"):
            is_custom = cur_c1 not in [c[0].upper() for c in NEON_COLORS]
            border = "2px solid #00F5FF" if is_custom else "1px solid rgba(255, 255, 255, 0.15)"
            bg = cur_c1 if is_custom else "#242429"
            fg = "#000000" if is_custom else "#EDEDED"
            self.btn_sub1_custom.setStyleSheet(f"background-color: {bg}; color: {fg}; font-weight: bold; border-radius: 6px; border: {border}; padding: 2px 8px;")

        cur_c2 = getattr(self, "_current_prev_color", "#00F5FF").upper()
        for hex_c, btn in getattr(self, "_sub2_color_buttons", {}).items():
            is_active = (hex_c.upper() == cur_c2)
            border = "2px solid #FFFFFF" if is_active else "1px solid rgba(255, 255, 255, 0.25)"
            btn.setStyleSheet(f"background-color: {hex_c}; border-radius: 6px; border: {border};")
        if hasattr(self, "btn_sub2_custom"):
            is_custom = cur_c2 not in [c[0].upper() for c in NEON_COLORS]
            border = "2px solid #00F5FF" if is_custom else "1px solid rgba(255, 255, 255, 0.15)"
            bg = cur_c2 if is_custom else "#242429"
            fg = "#000000" if is_custom else "#EDEDED"
            self.btn_sub2_custom.setStyleSheet(f"background-color: {bg}; color: {fg}; font-weight: bold; border-radius: 6px; border: {border}; padding: 2px 8px;")

    def _set_sub1_color(self, hex_code: str):
        self._current_tr_color = hex_code
        self._update_color_button_styles()
        self._on_style_slider_changed()

    def _pick_sub1_custom_color(self):
        c = QColorDialog.getColor(QColor(self._current_tr_color), self, t("btn_custom_color", "Altyazı Rengi Seç"))
        if c.isValid():
            self._set_sub1_color(c.name().upper())

    def _set_sub2_color(self, hex_code: str):
        self._current_prev_color = hex_code
        self._update_color_button_styles()
        self._on_style_slider_changed()

    def _pick_sub2_custom_color(self):
        c = QColorDialog.getColor(QColor(self._current_prev_color), self, t("btn_custom_color", "Altyazı Rengi Seç"))
        if c.isValid():
            self._set_sub2_color(c.name().upper())

    def _sync_compact_mode(self, enabled: bool):
        if hasattr(self, "chk_compact_overlay"):
            self.chk_compact_overlay.blockSignals(True)
            self.chk_compact_overlay.setChecked(enabled)
            self.chk_compact_overlay.blockSignals(False)

    def _on_style_slider_changed(self):
        sz = self.slider_font_size.value()
        op = self.slider_opacity.value()
        font_fam = self.combo_fonts.currentText()
        tr_color = getattr(self, "_current_tr_color", "#FFFFFF")
        tr_op = self.slider_tr_opacity.value() if hasattr(self, "slider_tr_opacity") else 100
        prev_color = getattr(self, "_current_prev_color", "#00F5FF")
        prev_op = self.slider_prev_opacity.value() if hasattr(self, "slider_prev_opacity") else 60
        compact = self.chk_compact_overlay.isChecked() if hasattr(self, "chk_compact_overlay") else False

        self.lbl_size_val.setText(f"{t('font_size')}: {sz} px")
        self.lbl_op_val.setText(f"{t('bg_opacity')}: %{op}")
        if hasattr(self, "lbl_tr_op_val"):
            self.lbl_tr_op_val.setText(f"{t('lbl_sub_opacity', 'Opaklık:')} %{tr_op}")
        if hasattr(self, "lbl_prev_op_val"):
            self.lbl_prev_op_val.setText(f"{t('lbl_sub_opacity', 'Opaklık:')} %{prev_op}")

        if hasattr(self, "settings"):
            self.settings.setValue("font_size", sz)
            self.settings.setValue("opacity", op)
            self.settings.setValue("font_family", font_fam)
            self.settings.setValue("sub_tr_color", tr_color)
            self.settings.setValue("sub_tr_opacity", tr_op)
            self.settings.setValue("sub_prev_color", prev_color)
            self.settings.setValue("sub_prev_opacity", prev_op)
            self.settings.setValue("compact_mode", compact)

        if hasattr(self.overlay, "apply_custom_style"):
            self.overlay.apply_custom_style(
                font_size_pt=sz,
                opacity_pct=op,
                font_family=font_fam,
                tr_color=tr_color,
                tr_opacity_pct=tr_op,
                prev_color=prev_color,
                prev_opacity_pct=prev_op,
                compact_mode=compact
            )

    def _open_history_dialog(self):
        from groundear.ui.history_dialog import SubtitleHistoryDialog
        if hasattr(self.overlay, "history_manager"):
            dlg = SubtitleHistoryDialog(self.overlay.history_manager, parent=self)
            dlg.exec()

    def _check_updates_action(self):
        import threading
        from groundear.utils.logger import get_logger
        log = get_logger()

        self.btn_check_update.setEnabled(False)
        self.btn_check_update.setText("⏳ Denetleniyor...")
        if hasattr(self, "lbl_update_status"):
            self.lbl_update_status.setText("GitHub sürüm sunucusuna bağlanılıyor...")
        log.info("[ControlPanel] Kullanıcı tarafından 'Güncellemeleri Denetle' tetiklendi.")

        def _worker():
            try:
                from groundear.utils.updater import check_for_updates
                info = check_for_updates(timeout_sec=4.0)
                log.info(f"[ControlPanel] Güncelleme sorgusu sonucu: {info.get('latest_version') if info else 'None'}")
                self.on_update_check_finished.emit(info)
            except Exception as e:
                log.error(f"[ControlPanel] Güncelleme denetimi arka plan hatası: {e}", exc_info=True)
                self.on_update_check_finished.emit(None)

        threading.Thread(target=_worker, daemon=True).start()

    def _handle_update_result(self, info):
        self.btn_check_update.setEnabled(True)
        self.btn_check_update.setText("🚀 Güncellemeleri Denetle")
        import groundear
        current_v = getattr(groundear, "__version__", "1.0.0")

        if not info:
            if hasattr(self, "lbl_update_status"):
                self.lbl_update_status.setText(f"✅ Sisteminiz güncel (v{current_v})")
            QMessageBox.information(
                self,
                "Güncelleme Durumu",
                f"Şu an en güncel kararlı sürümü (v{current_v}) kullanıyorsunuz veya GitHub sunucusunda yeni bir sürüm bulunamadı."
            )
            return

        if info.get("has_update"):
            latest_v = info.get("latest_version", "")
            if hasattr(self, "lbl_update_status"):
                self.lbl_update_status.setText(f"🎉 Yeni sürüm mevcut: v{latest_v}!")
            reply = QMessageBox.question(
                self,
                "Yeni Sürüm Bulundu!",
                f"Yeni sürüm mevcut: v{latest_v} (Mevcut: v{current_v})\n\n"
                f"Yenilikler:\n{info.get('release_notes', '')[:350]}\n\n"
                f"İndirme ve sürüm sayfasını tarayıcınızda açmak ister misiniz?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                import webbrowser
                webbrowser.open(info.get("html_url", "https://github.com/TunahanBasri/GroundEar/releases"))
        else:
            if hasattr(self, "lbl_update_status"):
                self.lbl_update_status.setText(f"✅ Sisteminiz güncel (v{current_v})")
            QMessageBox.information(
                self,
                "Sürüm Güncel",
                f"Tebrikler! GroundEar v{current_v} zaten en son sürümdür."
            )

    def _init_hotkeys(self):
        try:
            from groundear.ui.hotkeys import GlobalHotkeyManager
            self.hotkey_mgr = GlobalHotkeyManager(self)
            self.hotkey_mgr.hotkey_toggle_overlay.connect(self._toggle_overlay)
            self.hotkey_mgr.hotkey_toggle_pause.connect(self._toggle_stream)
            self.hotkey_mgr.hotkey_toggle_lock.connect(self.overlay.toggle_lock_click_through)
            if hasattr(self, "chk_hotkeys") and self.chk_hotkeys.isChecked():
                self.hotkey_mgr.start()
        except Exception as e:
            print(f"[Hotkeys Warning] Kısayol yöneticisi başlatılamadı: {e}")

    def _on_hotkeys_toggled(self, checked: bool):
        if hasattr(self, "hotkey_mgr"):
            if checked:
                self.hotkey_mgr.start()
                play_accessibility_cue("start")
            else:
                self.hotkey_mgr.stop()
                play_accessibility_cue("stop")
