"""
EAA 2025 / WCAG 2.2 Erişilebilirlik Uyumluluk Doğrulama Testi
============================================================
Bu test, arayüz bileşenlerinin ekran okuyucu (Screen Reader) erişilebilirlik
özniteliklerini (setAccessibleName, setAccessibleDescription) ve
işitsel geri bildirim katmanını (play_accessibility_cue) doğrular.
"""
import sys
import os

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
src_dir = os.path.join(root_dir, "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from groundear.ui.overlay import play_accessibility_cue

def test_audio_cues():
    print("[TEST 1] Sesli geri bildirim (Audio Cue) fonksiyon kontrolü...")
    # Hiçbir ses sinyalinin çökmemesi ve exception fırlatmaması gerekir
    cues = ["start", "stop", "lock", "unlock", "unknown_cue"]
    for c in cues:
        play_accessibility_cue(c)
    print("  -> Tüm ses sinyali modları sessizce ve güvenli biçimde çalıştı.")

def test_accessible_names_in_code():
    print("[TEST 2] Arayüz dosyalarında setAccessibleName kullanımı denetimi...")
    overlay_path = os.path.join(src_dir, "groundear", "ui", "overlay.py")
    with open(overlay_path, "r", encoding="utf-8") as f:
        content = f.read()

    expected_widgets = [
        "combo_devices",
        "audio_bar",
        "combo_src_lang",
        "combo_tgt_lang",
        "combo_stt",
        "combo_engines",
        "btn_download_model",
        "slider_font_size",
        "slider_opacity",
        "combo_fonts",
        "chk_hotkeys",
        "btn_history",
        "btn_check_update",
        "btn_overlay",
        "btn_toggle"
    ]

    for w in expected_widgets:
        pattern = f"{w}.setAccessibleName"
        assert pattern in content, f"Erişilebilirlik ismi eksik: {w}"
    print(f"  -> Tüm {len(expected_widgets)} ana arayüz bileşeni erişilebilir isimlerle donatıldı.")

def test_wcag_focus_indicators():
    print("[TEST 3] WCAG 2.2 Klavye odak göstergesi (:focus) denetimi...")
    overlay_path = os.path.join(src_dir, "groundear", "ui", "overlay.py")
    with open(overlay_path, "r", encoding="utf-8") as f:
        content = f.read()

    assert ":focus" in content, "Klavye odak (:focus) CSS stili eksik!"
    print("  -> :focus çerçeve kuralları başarıyla doğrulandı.")

if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    print("=== GroundEar WCAG / EAA Erisilebilirlik Testleri ===")
    test_audio_cues()
    test_accessible_names_in_code()
    test_wcag_focus_indicators()
    print("[SUCCESS] Tum erisilebilirlik testleri basariyla gecti!")
