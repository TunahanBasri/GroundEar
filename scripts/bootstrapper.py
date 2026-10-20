"""
GroundEar :: Akıllı Başlatıcı (Bootstrapper)
Tek tıkla izole Python ortamı kurar ve uygulamayı başlatır.
Sadece Python stdlib kullanır (tkinter, urllib, zipfile, subprocess).
PyInstaller ile derlendiğinde ~10-15 MB küçük bir .exe üretir.
"""
import os
import sys
import subprocess
import zipfile
import urllib.request
import urllib.error
import threading
import time
from pathlib import Path

# tkinter GUI (Python stdlib — harici paket değil)
import tkinter as tk
from tkinter import ttk, messagebox

# ── Sabitler ──────────────────────────────────────────────────
PYTHON_VERSION = "3.12.7"
PYTHON_ZIP_URL = f"https://www.python.org/ftp/python/{PYTHON_VERSION}/python-{PYTHON_VERSION}-embed-amd64.zip"
GET_PIP_URL = "https://bootstrap.pypa.io/get-pip.py"

# Dizin hesaplama: 
# Frozen EXE ise: Eğer exe dist/ içindeyse projenin kök dizinini (bir üst klasörü) otomatik tespit et
if getattr(sys, "frozen", False):
    exe_dir = Path(os.path.dirname(os.path.abspath(sys.executable)))
    if (exe_dir / "src" / "main.py").exists():
        ROOT = exe_dir
    elif (exe_dir.parent / "src" / "main.py").exists():
        ROOT = exe_dir.parent
    else:
        ROOT = exe_dir
else:
    script_dir = Path(os.path.dirname(os.path.abspath(__file__)))
    if (script_dir.parent / "src" / "main.py").exists():
        ROOT = script_dir.parent
    else:
        ROOT = script_dir

RUNTIME_DIR = ROOT / "_runtime"
PYTHON_EXE = RUNTIME_DIR / "python.exe"
PIP_EXE = RUNTIME_DIR / "Scripts" / "pip.exe"
READY_MARKER = RUNTIME_DIR / ".ready"
REQUIREMENTS = ROOT / "requirements.txt"
MAIN_PY = ROOT / "src" / "main.py"


# ══════════════════════════════════════════════════════════════
# GUI: Kurulum İlerleme Penceresi (Modern Dark Glass Dark Teması)
# ══════════════════════════════════════════════════════════════

def is_turkish_system() -> bool:
    """Sistem dilinin Türkçe olup olmadığını kontrol eder."""
    try:
        import locale
        loc = os.environ.get("LANG", "") or os.environ.get("LC_ALL", "")
        if not loc:
            try:
                loc = locale.getlocale()[0] or ""
            except Exception:
                loc = ""
        if not loc:
            try:
                loc = getattr(locale, "getdefaultlocale", lambda: ("", ""))()[0] or ""
            except Exception:
                loc = ""
        return loc.lower().startswith("tr")
    except Exception:
        return False


class BootstrapperGUI:
    """Son kullanıcıya kurulum ilerlemesini gösteren modern pencere."""

    # Apple iOS / macOS Modern Glass Dark renk paleti
    BG = "#1C1C1E"
    SURFACE = "#2C2C2E"
    ACCENT = "#0A84FF"
    GREEN = "#30D158"
    RED = "#FF3B30"
    TEXT = "#FFFFFF"
    TEXT_MUTED = "#8E8E93"

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("GroundEar")
        self.root.geometry("520x310")
        self.root.resizable(False, False)
        self.root.configure(bg=self.BG)
        self.cancel_event = threading.Event()
        self.current_proc = None
        self.is_tr = is_turkish_system()

        # Pencereyi ekranın ortasına konumlandır
        self.root.update_idletasks()
        w = 520
        h = 310
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

        # Uygulama simgesi
        try:
            icon_path = ROOT / "app_icon.ico"
            if icon_path.exists():
                self.root.iconbitmap(str(icon_path))
        except Exception:
            pass

        # ── Dil Değiştirici Buton (Top-Right Language Switcher) ──
        self.btn_lang = tk.Button(
            self.root,
            text="English" if self.is_tr else "Türkçe",
            font=("Segoe UI", 8),
            fg="#9CA3AF",
            bg=self.SURFACE,
            activeforeground="#FFFFFF",
            activebackground="#2C2C2E",
            relief="flat",
            padx=8,
            pady=2,
            cursor="hand2",
            command=self._toggle_language,
        )
        self.btn_lang.place(relx=1.0, rely=0.0, x=-14, y=14, anchor="ne")

        # ── Başlık ──
        tk.Label(
            self.root, text="GroundEar",
            font=("Segoe UI", 18, "bold"), fg=self.TEXT, bg=self.BG
        ).pack(pady=(20, 2))

        tagline = "Çevrimdışı Canlı Altyazı ve Çeviri Motoru" if self.is_tr else "Universal Game & Media Subtitler · 100% Offline"
        self.lbl_tagline = tk.Label(
            self.root, text=tagline,
            font=("Segoe UI", 10), fg=self.TEXT_MUTED, bg=self.BG
        )
        self.lbl_tagline.pack()

        # ── Durum Metni ──
        initial_status = "Hazırlanıyor..." if self.is_tr else "Initializing environment..."
        self.status_var = tk.StringVar(value=initial_status)
        self.lbl_status = tk.Label(
            self.root, textvariable=self.status_var,
            font=("Segoe UI", 11, "bold"), fg=self.ACCENT, bg=self.BG
        )
        self.lbl_status.pack(pady=(16, 4))

        # ── Alt Durum (Detay) ──
        self.detail_var = tk.StringVar(value="")
        tk.Label(
            self.root, textvariable=self.detail_var,
            font=("Segoe UI", 9), fg=self.TEXT_MUTED, bg=self.BG
        ).pack()

        # ── İlerleme Çubuğu ──
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Custom.Horizontal.TProgressbar",
            background=self.ACCENT,
            troughcolor=self.SURFACE,
            borderwidth=0,
            lightcolor=self.ACCENT,
            darkcolor=self.ACCENT,
        )
        self.progress = ttk.Progressbar(
            self.root, length=440, mode="determinate",
            style="Custom.Horizontal.TProgressbar"
        )
        self.progress.pack(pady=(10, 8))

        # ── İptal Et Butonu & Alt Bilgi ──
        btn_frame = tk.Frame(self.root, bg=self.BG)
        btn_frame.pack(pady=(0, 8))

        cancel_txt = "İptal Et" if self.is_tr else "Cancel"
        self.btn_cancel = tk.Button(
            btn_frame,
            text=cancel_txt,
            font=("Segoe UI", 9),
            fg="#D1D1D6",
            bg=self.SURFACE,
            activeforeground="#FFFFFF",
            activebackground="#3A3A3C",
            relief="flat",
            padx=16,
            pady=3,
            cursor="hand2",
            command=self._on_close,
        )
        self.btn_cancel.pack()

        # Lisans & Gizlilik Dipnotu (Sözleşme pop-up yerine zarif bilgilendirme)
        footer_txt = (
            "Lisans: PolyForm Noncommercial 1.0.0 · %100 Çevrimdışı & Güvenli"
            if self.is_tr else
            "License: PolyForm Noncommercial 1.0.0 · 100% Offline & Safe"
        )
        self.lbl_footer = tk.Label(
            self.root,
            text=footer_txt,
            font=("Segoe UI", 8),
            fg="#636366",
            bg=self.BG,
        )
        self.lbl_footer.pack(side="bottom", pady=(0, 6))

        # Pencere kapatma olayı
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._closed = False

    def _toggle_language(self):
        """Kullanıcının tek tıkla kurulum sihirbazı dilini Türkçe/İngilizce değiştirmesini sağlar."""
        self.is_tr = not self.is_tr
        self.btn_lang.config(text="English" if self.is_tr else "Türkçe")
        self.lbl_tagline.config(
            text="Çevrimdışı Canlı Altyazı ve Çeviri Motoru" if self.is_tr else "Universal Game & Media Subtitler · 100% Offline"
        )
        self.btn_cancel.config(text="İptal Et" if self.is_tr else "Cancel")
        self.lbl_footer.config(
            text="Lisans: PolyForm Noncommercial 1.0.0 · %100 Çevrimdışı & Güvenli" if self.is_tr else "License: PolyForm Noncommercial 1.0.0 · 100% Offline & Safe"
        )

    def _cleanup_temp_files(self):
        """İptal veya hata durumunda yarım kalan geçici indirmeleri temizler."""
        for temp_name in ["_python_temp.zip", "_get_pip_temp.py"]:
            try:
                (ROOT / temp_name).unlink(missing_ok=True)
            except Exception:
                pass

    def _on_close(self):
        """Kullanıcı kurulum sırasında çıkmak veya iptal etmek isterse."""
        msg_title = "GroundEar"
        msg_text = (
            "Kurulum devam ediyor. İptal etmek istediğinize emin misiniz?\n\nİptal ederseniz geçici dosyalar temizlenir."
            if self.is_tr else
            "Setup is in progress. Are you sure you want to cancel?\n\nTemporary download files will be cleaned up."
        )
        if messagebox.askyesno(msg_title, msg_text):
            self._closed = True
            self.cancel_event.set()
            if self.current_proc:
                try:
                    self.current_proc.terminate()
                except Exception:
                    pass
            self._cleanup_temp_files()
            self.root.destroy()
            sys.exit(0)

    def set_status(self, text: str, detail: str = ""):
        """Ana durum metnini günceller (thread-safe)."""
        if self._closed:
            return
        try:
            self.root.after(0, lambda: self.status_var.set(text))
            if detail:
                self.root.after(0, lambda: self.detail_var.set(detail))
        except Exception:
            pass

    def set_progress(self, value: int):
        """İlerleme çubuğunu günceller (thread-safe)."""
        if self._closed:
            return
        try:
            self.root.after(0, lambda: self.progress.configure(value=min(100, max(0, value))))
        except Exception:
            pass

    def show_error(self, message: str):
        """Hata mesajı gösterir."""
        try:
            self.root.after(0, lambda: self._show_error_dialog(message))
        except Exception:
            pass

    def _show_error_dialog(self, message: str):
        self.status_var.set("Kurulum Hatası")
        self.lbl_status.configure(fg=self.RED)
        messagebox.showerror("GroundEar - Kurulum Hatası", message)

    def close(self):
        """Pencereyi kapatır."""
        self._closed = True
        try:
            self.root.after(0, self.root.destroy)
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════
# İndirme ve Kurulum İşlemleri
# ══════════════════════════════════════════════════════════════

def download_file(url: str, dest: Path, gui: BootstrapperGUI, label: str) -> bool:
    """URL'den dosya indirir. İlerleme çubuğunu günceller ve iptali dinler."""
    if gui.cancel_event.is_set():
        return False
    dl_status = f"{label} indiriliyor..." if gui.is_tr else f"Downloading {label}..."
    gui.set_status(dl_status, url.split("/")[-1])
    try:
        req = urllib.request.urlopen(url, timeout=60)
        total = int(req.headers.get("Content-Length", 0))
        downloaded = 0
        with open(dest, "wb") as f:
            while True:
                if gui.cancel_event.is_set():
                    dest.unlink(missing_ok=True)
                    return False
                chunk = req.read(16384)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = int(downloaded / total * 100)
                    gui.set_progress(pct)
                    size_mb = downloaded / (1024 * 1024)
                    total_mb = total / (1024 * 1024)
                    dl_pct = f"{label} indiriliyor... %{pct}" if gui.is_tr else f"Downloading {label}... {pct}%"
                    gui.set_status(
                        dl_pct,
                        f"{size_mb:.1f} MB / {total_mb:.1f} MB"
                    )
        return True
    except (urllib.error.URLError, OSError) as e:
        if not gui.cancel_event.is_set():
            err_msg = (
                f"{label} indirilemedi.\n\nİnternet bağlantınızı kontrol edin.\nHata: {e}"
                if gui.is_tr else
                f"Failed to download {label}.\n\nPlease check your internet connection.\nError: {e}"
            )
            gui.show_error(err_msg)
        dest.unlink(missing_ok=True)
        return False


def run_pip(args: list, gui: BootstrapperGUI, description: str) -> bool:
    """pip komutunu çalıştırır, çıktıyı detay satırında gösterir ve iptali yönetir."""
    if gui.cancel_event.is_set():
        return False
    wait_sub = "Gerekli kütüphaneler kuruluyor, lütfen bekleyin." if gui.is_tr else "Installing required runtime libraries, please wait."
    gui.set_status(f"{description}...", wait_sub)
    cmd = [str(PYTHON_EXE), "-m", "pip"] + args + ["--no-warn-script-location", "--disable-pip-version-check"]
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        gui.current_proc = proc
        for line in proc.stdout:
            if gui.cancel_event.is_set():
                proc.terminate()
                return False
            line = line.strip()
            if line:
                gui.set_status(f"{description}...", line[:80])
        proc.wait()
        gui.current_proc = None
        if gui.cancel_event.is_set():
            return False
        if proc.returncode != 0:
            err_msg = f"'{description}' adımı başarısız oldu.\nHata kodu: {proc.returncode}" if gui.is_tr else f"'{description}' failed.\nError code: {proc.returncode}"
            gui.show_error(err_msg)
            return False
        return True
    except Exception as e:
        gui.current_proc = None
        if not gui.cancel_event.is_set():
            err_msg = f"'{description}' çalıştırılamadı.\nHata: {e}" if gui.is_tr else f"Failed to execute '{description}'.\nError: {e}"
            gui.show_error(err_msg)
        return False


def setup_python(gui: BootstrapperGUI) -> bool:
    """İzole Python ortamını sıfırdan kurar."""

    # ── 1. Python İndir ve Aç ─────────────────────────────────
    if gui.cancel_event.is_set():
        return False
    gui.set_progress(0)
    zip_path = ROOT / "_python_temp.zip"

    if not PYTHON_EXE.exists():
        py_label = f"Python {PYTHON_VERSION}" if not gui.is_tr else f"Python {PYTHON_VERSION} çekirdeği"
        if not download_file(PYTHON_ZIP_URL, zip_path, gui, py_label):
            return False

        ext_status = "Python ortamı ayıklanıyor..." if gui.is_tr else "Extracting Python runtime..."
        gui.set_status(ext_status, str(RUNTIME_DIR))
        gui.set_progress(15)
        RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(RUNTIME_DIR)
        except zipfile.BadZipFile:
            bad_zip_err = "İndirilen Python dosyası bozuk. Lütfen tekrar deneyin." if gui.is_tr else "Downloaded Python zip is corrupt. Please try again."
            gui.show_error(bad_zip_err)
            zip_path.unlink(missing_ok=True)
            return False
        zip_path.unlink(missing_ok=True)

        for pth_file in RUNTIME_DIR.glob("python*._pth"):
            text = pth_file.read_text(encoding="utf-8")
            if "#import site" in text:
                text = text.replace("#import site", "import site")
                pth_file.write_text(text, encoding="utf-8")

        py_ready_status = "Python çekirdeği hazırlandı." if gui.is_tr else "Python runtime ready."
        ver_label = f"Sürüm: {PYTHON_VERSION}" if gui.is_tr else f"Version: {PYTHON_VERSION}"
        gui.set_status(py_ready_status, ver_label)
        gui.set_progress(20)
    else:
        py_exist_status = "Python çekirdeği mevcut." if gui.is_tr else "Python runtime verified."
        gui.set_status(py_exist_status, str(PYTHON_EXE))
        gui.set_progress(20)

    # ── 2. pip Kur ────────────────────────────────────────────
    if gui.cancel_event.is_set():
        return False
    if not PIP_EXE.exists():
        pip_script = ROOT / "_get_pip_temp.py"
        pip_label = "pip paket yöneticisi" if gui.is_tr else "pip package manager"
        if not download_file(GET_PIP_URL, pip_script, gui, pip_label):
            return False

        pip_installing = "pip paket yöneticisi kuruluyor..." if gui.is_tr else "Installing pip package manager..."
        gui.set_status(pip_installing)
        gui.set_progress(25)
        try:
            result = subprocess.run(
                [str(PYTHON_EXE), str(pip_script), "--no-warn-script-location"],
                capture_output=True, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            if result.returncode != 0:
                pip_fail = f"pip kurulamadı.\n{result.stderr[:500]}" if gui.is_tr else f"Failed to install pip.\n{result.stderr[:500]}"
                gui.show_error(pip_fail)
                return False
        except Exception as e:
            pip_fail = f"pip kurulamadı.\nHata: {e}" if gui.is_tr else f"Failed to install pip.\nError: {e}"
            gui.show_error(pip_fail)
            return False
        finally:
            pip_script.unlink(missing_ok=True)

        pip_ready = "pip başarıyla kuruldu." if gui.is_tr else "pip installed successfully."
        gui.set_status(pip_ready)
        gui.set_progress(30)
    else:
        gui.set_progress(30)

    # ── 3. Gerekli Paketlerin Kurulumu (Lightweight-C++, ~350 MB) ───
    if gui.cancel_event.is_set():
        return False
    gui.set_progress(40)
    if REQUIREMENTS.exists():
        req_desc = "Temel yapay zeka paketleri kuruluyor (~350 MB)" if gui.is_tr else "Installing lightweight runtime packages (~350 MB)"
        if not run_pip(
            ["install", "-r", str(REQUIREMENTS)],
            gui, req_desc
        ):
            return False
    gui.set_progress(95)

    if gui.cancel_event.is_set():
        return False

    # ── 5. Hazır İşaretçisi ───────────────────────────────────
    READY_MARKER.write_text("ok", encoding="utf-8")
    done_title = "Kurulum başarıyla tamamlandı!" if gui.is_tr else "Setup completed successfully!"
    done_sub = "GroundEar Kontrol Masası başlatılıyor..." if gui.is_tr else "Launching GroundEar Control Panel..."
    gui.set_status(done_title, done_sub)
    gui.set_progress(100)
    time.sleep(1.2)  # Kullanıcı tamamlandı mesajını görsün
    return True



# ══════════════════════════════════════════════════════════════
# Ana Giriş Noktası
# ══════════════════════════════════════════════════════════════

def launch_app():
    """Ana uygulamayı izole Python ile başlatır."""
    env = os.environ.copy()
    env["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
    subprocess.Popen(
        [str(PYTHON_EXE), str(MAIN_PY)] + sys.argv[1:],
        env=env,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
    )


def main():
    # Gerekli dosyalar yerinde mi kontrol et
    if not MAIN_PY.exists():
        messagebox.showerror(
            "GroundEar",
            f"Uygulama dosyaları bulunamadı.\n\n"
            f"Beklenen konum: {MAIN_PY}\n\n"
            f"Lütfen GroundEar.exe dosyasının proje klasörünün "
            f"kök dizininde olduğundan emin olun."
        )
        sys.exit(1)

    if not REQUIREMENTS.exists():
        messagebox.showerror(
            "GroundEar",
            f"requirements.txt bulunamadı.\n\n"
            f"Beklenen konum: {REQUIREMENTS}"
        )
        sys.exit(1)

    # Zaten kuruluysa doğrudan başlat (2-3 saniye)
    if READY_MARKER.exists() and PYTHON_EXE.exists():
        launch_app()
        return

    # ── İlk Kurulum Öncesi Şeffaf Bilgilendirme ve Onay ───────────
    is_tr = is_turkish_system()
    prompt_title = "GroundEar :: Kurulum Onayı" if is_tr else "GroundEar :: Setup Confirmation"
    prompt_msg = (
        "GroundEar'ın çalışabilmesi için izole hafif çalışma ortamı (~350 MB) kurulacaktır.\n\n"
        "Kurulumu başlatmak istiyor musunuz?"
        if is_tr else
        "GroundEar requires an isolated lightweight runtime (~350 MB) to execute.\n\n"
        "Would you like to proceed with the setup?"
    )
    prompt_root = tk.Tk()
    prompt_root.withdraw()
    try:
        confirmed = messagebox.askyesno(prompt_title, prompt_msg)
    finally:
        prompt_root.destroy()

    if not confirmed:
        sys.exit(0)

    # ── İlk Kurulum: GUI Aç ──────────────────────────────────
    gui = BootstrapperGUI()

    def run_setup():
        try:
            success = setup_python(gui)
            gui.close()
            if success:
                launch_app()
        except Exception as e:
            gui.show_error(
                f"Beklenmeyen bir hata oluştu:\n\n{e}\n\n"
                f"Lütfen _runtime klasörünü silip tekrar deneyin."
            )

    # Kurulumu arka plan iş parçacığında çalıştır (GUI donmasın)
    thread = threading.Thread(target=run_setup, daemon=True)
    thread.start()
    gui.root.mainloop()


if __name__ == "__main__":
    main()
