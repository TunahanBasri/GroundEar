"""
GroundEar :: Windows Global Kısayol Tuşları Yöneticisi (Zero-Dependency Win32 API)
=============================================================================
Tam ekran oyun oynarken veya film izlerken:
- Ctrl + Alt + H : Altyazıyı Gizle / Göster
- Ctrl + Alt + P : Çeviriyi Duraklat / Devam Ettir
- Ctrl + Alt + L : Altyazı Penceresini Kilitle (Click-Through Modu)
Harici pip paketine ihtiyaç duymadan yerel Win32 API ile çalışır.
"""

import sys
import threading
from typing import Callable, Optional

try:
    from PySide6.QtCore import QObject, Signal
except ImportError:
    class QObject:
        def __init__(self, *args, **kwargs): pass
    def Signal(*args):
        class DummySignal:
            def connect(self, *args): pass
            def emit(self, *args): pass
        return DummySignal()

# Win32 Sabitleri
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012

HOTKEY_ID_TOGGLE_OVERLAY = 101   # Ctrl + Alt + H
HOTKEY_ID_TOGGLE_PAUSE = 102     # Ctrl + Alt + P
HOTKEY_ID_TOGGLE_LOCK = 103      # Ctrl + Alt + L
HOTKEY_ID_TOGGLE_LOCK_SHIFT = 104 # Ctrl + Shift + L


class GlobalHotkeyManager(QObject):
    """
    Windows genelinde çalışan arka plan kısayol yöneticisi.
    PySide6 sinyalleri ile ana arayüze thread-safe bildirim gönderir.
    """

    hotkey_toggle_overlay = Signal()
    hotkey_toggle_pause = Signal()
    hotkey_toggle_lock = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_running = False
        self._thread: Optional[threading.Thread] = None
        self._thread_id: Optional[int] = None
        self.enabled = False

    def start(self):
        """Global kısayol dinleyicisini başlatır (yalnızca Windows)."""
        if sys.platform != "win32" or self.is_running:
            return

        self.is_running = True
        self.enabled = True
        self._thread = threading.Thread(target=self._message_loop, daemon=True, name="GlobalHotkeyThread")
        self._thread.start()

    def stop(self):
        """Global kısayol dinleyicisini durdurur ve kayıtları temizler."""
        if not self.is_running:
            return

        self.is_running = False
        self.enabled = False
        if sys.platform == "win32" and self._thread_id:
            try:
                import ctypes
                ctypes.windll.user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
            except Exception:
                pass
        self._thread = None
        self._thread_id = None

    def _message_loop(self):
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        self._thread_id = kernel32.GetCurrentThreadId()

        # 1. Kısayolları Win32 Sistemine Kaydet (Ctrl + Alt + H/P/L ve Ctrl + Shift + L)
        # MOD_NOREPEAT (0x4000) tuşa basılı tutulduğunda arka arkaya tetiklenmeyi önler
        mods = MOD_CONTROL | MOD_ALT | MOD_NOREPEAT
        mods_shift = MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT

        # H: 0x48, P: 0x50, L: 0x4C
        h_ok = user32.RegisterHotKey(None, HOTKEY_ID_TOGGLE_OVERLAY, mods, 0x48)
        p_ok = user32.RegisterHotKey(None, HOTKEY_ID_TOGGLE_PAUSE, mods, 0x50)
        l_ok = user32.RegisterHotKey(None, HOTKEY_ID_TOGGLE_LOCK, mods, 0x4C)
        l_shift_ok = user32.RegisterHotKey(None, HOTKEY_ID_TOGGLE_LOCK_SHIFT, mods_shift, 0x4C)

        from groundear.utils.logger import get_logger
        logger = get_logger()
        if not h_ok:
            logger.warning("[Hotkeys] Ctrl+Alt+H kısayolu kaydedilemedi (başka bir uygulama kullanıyor olabilir).")
        if not p_ok:
            logger.warning("[Hotkeys] Ctrl+Alt+P kısayolu kaydedilemedi (başka bir uygulama kullanıyor olabilir).")
        if not (l_ok or l_shift_ok):
            logger.warning("[Hotkeys] Ctrl+Alt+L veya Ctrl+Shift+L kısayolları kaydedilemedi.")

        class MSG(ctypes.Structure):
            _fields_ = [
                ("hwnd", wintypes.HWND),
                ("message", wintypes.UINT),
                ("wParam", wintypes.WPARAM),
                ("lParam", wintypes.LPARAM),
                ("time", wintypes.DWORD),
                ("pt", wintypes.POINT)
            ]

        msg = MSG()

        try:
            while self.is_running:
                # Win32 GetMessage engeller ve olay bekler (0 CPU tüketimi)
                res = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                if res <= 0:
                    break

                if msg.message == WM_HOTKEY and self.enabled:
                    hotkey_id = msg.wParam
                    if hotkey_id == HOTKEY_ID_TOGGLE_OVERLAY:
                        self.hotkey_toggle_overlay.emit()
                    elif hotkey_id == HOTKEY_ID_TOGGLE_PAUSE:
                        self.hotkey_toggle_pause.emit()
                    elif hotkey_id in (HOTKEY_ID_TOGGLE_LOCK, HOTKEY_ID_TOGGLE_LOCK_SHIFT):
                        self.hotkey_toggle_lock.emit()
        finally:
            # Temizlik
            user32.UnregisterHotKey(None, HOTKEY_ID_TOGGLE_OVERLAY)
            user32.UnregisterHotKey(None, HOTKEY_ID_TOGGLE_PAUSE)
            user32.UnregisterHotKey(None, HOTKEY_ID_TOGGLE_LOCK)
            user32.UnregisterHotKey(None, HOTKEY_ID_TOGGLE_LOCK_SHIFT)
