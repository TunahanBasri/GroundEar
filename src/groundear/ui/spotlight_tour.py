"""
GroundEar :: İnteraktif Spotlight Tour Onboarding Widget'ı
=============================================================================
Maskeli odaklama katmanı.
Kontrol Masası üzerindeki kritik 5 bileşeni sırayla aydınlatır, ekranı karartır
ve kullanıcıyı adım adım yönlendirir.
"""

from typing import List, Dict, Any, Optional
from groundear.ui.i18n import t
try:
    from PySide6.QtCore import Qt, QRectF, QPoint, Signal, QEvent
    from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QFont, QKeyEvent, QMouseEvent
    from PySide6.QtWidgets import (
        QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame
    )
    HAS_QT = True
except ImportError:
    HAS_QT = False
    class QEvent:
        class Type:
            Resize = 14
    class QWidget:
        def __init__(self, *args, **kwargs): pass
        def setAttribute(self, *args): pass
        def setFocusPolicy(self, *args): pass
        def resize(self, *args): pass
        def parent(self): return None
        def installEventFilter(self, *args): pass
        def hide(self): pass
        def show(self): pass
        def raise_(self): pass
        def setFocus(self): pass
        def update(self): pass
        def width(self): return 480
        def height(self): return 600
        def rect(self): return QRectF(0, 0, 480, 600)
    class QLabel(QWidget):
        def __init__(self, *args, **kwargs): pass
        def setText(self, *args): pass
        def setStyleSheet(self, *args): pass
        def setWordWrap(self, *args): pass
    class QPushButton(QWidget):
        def __init__(self, *args, **kwargs):
            self.clicked = Signal()
        def setCursor(self, *args): pass
        def setStyleSheet(self, *args): pass
        def setGeometry(self, *args): pass
    class QFrame(QWidget):
        def __init__(self, *args, **kwargs): pass
        def setStyleSheet(self, *args): pass
        def adjustSize(self): pass
        def setFixedWidth(self, *args): pass
        def sizeHint(self):
            class Hint:
                def height(self): return 100
            return Hint()
        def move(self, *args): pass
    class QVBoxLayout:
        def __init__(self, *args): pass
        def setContentsMargins(self, *args): pass
        def setSpacing(self, *args): pass
        def addWidget(self, *args): pass
    class QHBoxLayout(QVBoxLayout): pass
    def Signal(*args):
        class DummySignal:
            def connect(self, *args): pass
            def emit(self, *args): pass
        return DummySignal()
    class QRectF:
        def __init__(self, *args): pass
        def isEmpty(self): return False
        def contains(self, *args): return True
        def left(self): return 10
        def bottom(self): return 100
        def top(self): return 20
    class QPoint:
        def __init__(self, *args): pass
        def x(self): return 0
        def y(self): return 0
    QPainter = QColor = QPen = QPainterPath = QFont = QKeyEvent = QMouseEvent = None
    class Qt:
        class WidgetAttribute:
            WA_TransparentForMouseEvents = 0
            WA_NoSystemBackground = 1
        class FocusPolicy:
            StrongFocus = 1
        class CursorShape:
            PointingHandCursor = 1
        class Key:
            Key_Escape = 0x01000000
        class BrushStyle:
            NoBrush = 0



class SpotlightTourWidget(QWidget):
    """
    Ekranı karartarak sadece aktif hedef bileşeni aydınlatan interaktif onboarding katmanı.
    """

    tour_completed = Signal()
    step_changed = Signal(int)

    def __init__(self, parent: QWidget, steps: Optional[List[Dict[str, Any]]] = None):
        super().__init__(parent)
        self.steps = steps or []
        self.current_step_idx = 0
        self.target_rect: QRectF = QRectF()

        # Pencere ve çizim bayrakları
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.resize(parent.size())

        # Ebeveyn yeniden boyutlandığında tour widget da boyutunu korusun
        if parent:
            parent.installEventFilter(self)

        # ── 1. Sağ Üst: Eğitimi Atla Butonu ─────────────────────────
        self.btn_skip = QPushButton(t("tour_skip_btn", "Skip Tour (Esc)"), self)
        self.btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_skip.setStyleSheet("""
            QPushButton {
                background-color: rgba(36, 36, 41, 0.88);
                color: #A1A1AA;
                border: 1px solid rgba(255, 255, 255, 0.16);
                border-radius: 8px;
                padding: 6px 14px;
                font-size: 11px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2F2F36;
                color: #FFFFFF;
                border-color: rgba(255, 255, 255, 0.35);
            }
        """)
        self.btn_skip.clicked.connect(self.skip_tour)

        # ── 2. Açıklama Baloncuğu (Tooltip Card) ─────────────────────
        self.card = QFrame(self)
        self.card.setStyleSheet("""
            QFrame {
                background-color: #18181B;
                border: 1px solid rgba(99, 102, 241, 0.55);
                border-radius: 10px;
                padding: 10px 14px;
            }
        """)
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(12, 10, 12, 10)
        card_layout.setSpacing(4)

        self.lbl_card_title = QLabel("Adım")
        self.lbl_card_title.setStyleSheet("""
            color: #818CF8;
            font-size: 12px;
            font-weight: bold;
            background: transparent;
            border: none;
        """)

        self.lbl_card_desc = QLabel("Açıklama")
        self.lbl_card_desc.setWordWrap(True)
        self.lbl_card_desc.setStyleSheet("""
            color: #EDEDED;
            font-size: 11px;
            line-height: 1.4;
            background: transparent;
            border: none;
        """)

        self.lbl_card_hint = QLabel(t("tour_hint_next", "👉 Click to continue"))
        self.lbl_card_hint.setStyleSheet("""
            color: #A1A1AA;
            font-size: 10px;
            font-style: italic;
            background: transparent;
            border: none;
            margin-top: 4px;
        """)

        # İleri / Bitir Butonu
        action_row = QHBoxLayout()
        action_row.setContentsMargins(0, 4, 0, 0)
        action_row.addWidget(self.lbl_card_hint)
        action_row.addStretch()
        self.btn_next = QPushButton(t("tour_next_btn", "Next →"), self.card)
        self.btn_next.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_next.setStyleSheet("""
            QPushButton {
                background-color: #4F46E5;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 4px 12px;
                font-size: 11px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #4338CA;
            }
        """)
        self.btn_next.clicked.connect(self._advance_step)
        action_row.addWidget(self.btn_next)

        card_layout.addWidget(self.lbl_card_title)
        card_layout.addWidget(self.lbl_card_desc)
        card_layout.addLayout(action_row)

        self._update_skip_button_pos()
        self.hide()

    def set_steps(self, steps: List[Dict[str, Any]]):
        """Tur adımlarını belirler ve ilk adıma hazırlar."""
        self.steps = steps
        self.current_step_idx = 0

    def start_tour(self):
        """Turu başlatır ve ilk hedefi aydınlatır."""
        if not self.steps:
            return
        self.current_step_idx = 0
        self.resize(self.parent().size())
        self._update_skip_button_pos()
        self.show()
        self.raise_()
        self.setFocus()
        self._show_step(0)

    def _advance_step(self):
        """Sonraki tura ilerler veya son adımdaysa turu tamamlar."""
        next_idx = self.current_step_idx + 1
        if next_idx < len(self.steps):
            self._show_step(next_idx)
        else:
            self.complete_tour()

    def _show_step(self, step_idx: int):
        """Belirtilen adımı gösterir, hedef bileşenin koordinatlarını hesaplar."""
        if step_idx >= len(self.steps):
            self.complete_tour()
            return

        self.current_step_idx = step_idx
        step = self.steps[step_idx]

        # Adıma özel hazırlık hook'u (örn: Sekme değiştirme)
        on_enter = step.get("on_enter")
        if callable(on_enter):
            try:
                on_enter()
            except Exception:
                pass

        target_widget = step.get("widget")

        if not target_widget or not target_widget.isVisible():
            # Widget görünür değilse sonrakine geç
            self._show_step(step_idx + 1)
            return

        # Hedef bileşenin global konumunu alıp bu widget koordinatlarına çevir
        global_pos = target_widget.mapToGlobal(QPoint(0, 0))
        local_pos = self.mapFromGlobal(global_pos)
        w = target_widget.width()
        h = target_widget.height()

        # 6 px pay ekle
        self.target_rect = QRectF(local_pos.x() - 6, local_pos.y() - 6, w + 12, h + 12)

        # Kart içeriğini güncelle
        self.lbl_card_title.setText(step.get("title", f"Adım {step_idx + 1}/{len(self.steps)}"))
        self.lbl_card_desc.setText(step.get("desc", ""))

        is_last = (step_idx == len(self.steps) - 1)
        if is_last:
            self.btn_next.setText(step.get("btn_text", t("tour_finish_btn", "Finish Tour")))
            self.lbl_card_hint.setText(t("tour_hint_finish", "👉 Click to finish"))
        else:
            self.btn_next.setText(step.get("btn_text", t("tour_next_btn", "Next →")))
            self.lbl_card_hint.setText(t("tour_hint_next", "👉 Click to continue"))

        self.card.adjustSize()

        # Kart konumlandırması: Hedefin altına yerleştir; sığmıyorsa üstüne al
        card_w = min(400, max(280, int(self.width() * 0.82)))
        self.card.setFixedWidth(card_w)
        self.card.adjustSize()
        card_h = self.card.sizeHint().height()

        card_x = max(16, min(int(self.target_rect.left()), self.width() - card_w - 16))
        card_y = int(self.target_rect.bottom() + 10)

        if card_y + card_h > self.height() - 20:
            # Altta yer yoksa hedefin üstüne koy
            card_y = max(40, int(self.target_rect.top() - card_h - 10))

        self.card.move(card_x, card_y)
        self.card.raise_()
        self.btn_skip.raise_()
        self.update()
        self.step_changed.emit(step_idx)

    def _update_skip_button_pos(self):
        """Atla butonunu pencerenin sağ üstüne sabitler."""
        btn_w = 124
        btn_h = 30
        self.btn_skip.setGeometry(self.width() - btn_w - 16, 14, btn_w, btn_h)

    def eventFilter(self, obj, event):
        """Ebeveyn pencere boyutu değiştiğinde tour widget'ı senkronize eder."""
        if obj == self.parent() and event.type() == QEvent.Type.Resize:
            self.resize(self.parent().size())
            self._update_skip_button_pos()
            if self.isVisible() and self.steps:
                self._show_step(self.current_step_idx)
        return super().eventFilter(obj, event)

    def paintEvent(self, event):
        """
        Maskeli karartma ve odaklama:
        Tüm pencereden hedef dikdörtgen çıkarılır ve arta kalan alan rgba(0,0,0,195) ile boyanır.
        Hedef etrafına neon indigo çizgi çekilir.
        """
        if not self.isVisible() or self.target_rect.isEmpty():
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 1. Tüm ekran yolu
        full_path = QPainterPath()
        full_path.addRect(QRectF(self.rect()))

        # 2. Aydınlatılacak hedef bileşen yolu (yuvarlatılmış delik)
        target_path = QPainterPath()
        target_path.addRoundedRect(self.target_rect, 8, 8)

        # 3. Farkı al (Ekrandan hedefi çıkar = Karartma Katmanı)
        mask_path = full_path.subtracted(target_path)
        painter.fillPath(mask_path, QColor(0, 0, 0, 195))

        # 4. Hedef etrafına neon indigo vurgu çizgisi (Glow Ring)
        glow_pen = QPen(QColor(99, 102, 241, 230), 2)
        painter.setPen(glow_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(self.target_rect, 8, 8)

        painter.end()

    def mousePressEvent(self, event: QMouseEvent):
        """
        Kullanıcı ekrana tıkladığında:
        Eğer tıklama aydınlatılan hedef bileşenin içinde ise bir sonraki adıma geçer.
        Rastgele boş alanlara tıklanırsa ilerlemez.
        """
        pos = event.position()
        if self.target_rect.contains(pos):
            self._advance_step()
        else:
            # Boş alana tıklandı, widget üzerinde işlem yapılmaz
            event.accept()

    def keyPressEvent(self, event: QKeyEvent):
        """Escape tuşuna basıldığında tur doğrudan atlanır."""
        if event.key() == Qt.Key.Key_Escape:
            self.skip_tour()
            event.accept()
        else:
            super().keyPressEvent(event)

    def complete_tour(self):
        """Tur tüm adımlarıyla başarıyla tamamlandı."""
        self.hide()
        self.tour_completed.emit()

    def skip_tour(self):
        """Kullanıcı turu atladı veya Esc'ye bastı."""
        self.hide()
        self.tour_completed.emit()
