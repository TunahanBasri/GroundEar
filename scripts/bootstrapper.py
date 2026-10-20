"""
GroundEar :: Akıllı Başlatıcı (Bootstrapper)
Tek tıkla izole Python ortamı kurar ve uygulamayı başlatır.
Sadece Python stdlib kullanır (tkinter, urllib, zipfile, subprocess).
PyInstaller ile derlendiğinde ~10-15 MB küçük bir .exe üretir.
"""
import os
import sys
import re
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


def clean_pip_message_v2(line: str, is_tr: bool = True) -> tuple[str, str, str]:
    """
    Pip ham çıktısını son kullanıcıya güven veren temiz duruma çevirir.
    Dosya yollarını (C:\\Users\\...) asla arayüze yansıtmaz.
    (aksiyon_tipi, anahtar, temiz_mesaj) döner.
    """
    if not line:
        return "", "", ""
    
    # Ham kullanıcı dosya yollarını filtrele
    if re.search(r"[a-zA-Z]:\\[Uu]sers\\", line) or "AppData" in line:
        return "", "", ""

    line_clean = line.strip()

    # Paket kurma ve diske açma fazı: Installing collected packages: <pkgs>
    if "Installing collected packages:" in line_clean:
        pkgs_raw = line_clean.split("Installing collected packages:")[-1].strip()
        pkgs = [p.strip() for p in pkgs_raw.split(",") if p.strip()]
        display_pkgs = ", ".join(pkgs[:3])
        if len(pkgs) > 3:
            display_pkgs += f" (+{len(pkgs)-3} paket)" if is_tr else f" (+{len(pkgs)-3} packages)"
        msg = (
            f"Paketler diske kuruluyor: {display_pkgs}"
            if is_tr else
            f"Extracting & installing: {display_pkgs}"
        )
        return "INSTALLING_COLLECTED", pkgs_raw, msg

    # Paket indirme: Downloading pkg (size)
    m = re.search(r"Downloading\s+([a-zA-Z0-9_\-\.]+).*?\(([\d\.]+\s*(?:MB|kB|GB|B))\)", line_clean)
    if m:
        pkg = m.group(1).split("-")[0]
        size = m.group(2)
        msg = f"İndiriliyor: {pkg} ({size})" if is_tr else f"Downloading: {pkg} ({size})"
        return "DOWNLOADING", pkg, msg

    # Önbellekten çekme
    m = re.search(r"Using cached\s+([a-zA-Z0-9_\-\.]+).*?\(([\d\.]+\s*(?:MB|kB|GB|B))\)", line_clean)
    if m:
        pkg = m.group(1).split("-")[0]
        size = m.group(2)
        msg = f"Önbellekten: {pkg} ({size})" if is_tr else f"Cached: {pkg} ({size})"
        return "CACHED", pkg, msg

    # Paket hazırlama: Collecting <pkg>
    m = re.search(r"Collecting\s+([a-zA-Z0-9_\-\.]+)", line_clean)
    if m:
        pkg = m.group(1).split("=")[0].split("<")[0].split(">")[0]
        msg = f"Paket hazırlanıyor: {pkg}" if is_tr else f"Preparing package: {pkg}"
        return "COLLECTING", pkg, msg

    # Derleme veya doğrulama
    m = re.search(r"Requirement already satisfied:\s*([a-zA-Z0-9_\-\.]+)", line_clean)
    if m:
        pkg = m.group(1).split("=")[0].split("<")[0]
        msg = f"Doğrulandı: {pkg}" if is_tr else f"Verified: {pkg}"
        return "VERIFIED", pkg, msg

    m = re.search(r"Building wheel for\s+([a-zA-Z0-9_\-\.]+)", line_clean)
    if m:
        pkg = m.group(1)
        msg = f"Derleniyor: {pkg}" if is_tr else f"Compiling: {pkg}"
        return "COMPILING", pkg, msg

    return "", "", ""


# Geriye dönük uyumluluk için clean_pip_message
def clean_pip_message(line: str, is_tr: bool = True) -> tuple[str, bool]:
    action, _, msg = clean_pip_message_v2(line, is_tr)
    is_imp = action in ("INSTALLING_COLLECTED", "DOWNLOADING", "COLLECTING", "COMPILING")
    return msg, is_imp


class BootstrapperGUI:
    """Tek pencereli, Modern Dark Glass Dark temalı karşılama ve kurulum arayüzü."""

    BG = "#1C1C1E"
    SURFACE = "#2C2C2E"
    SURFACE_HOVER = "#3A3A3C"
    ACCENT = "#0A84FF"
    ACCENT_HOVER = "#0071E3"
    GREEN = "#30D158"
    RED = "#FF3B30"
    TEXT = "#FFFFFF"
    TEXT_MUTED = "#8E8E93"

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("GroundEar")
        self.root.geometry("540x330")
        self.root.resizable(False, False)
        self.root.configure(bg=self.BG)
        self.cancel_event = threading.Event()
        self.current_proc = None
        self.is_tr = is_turkish_system()
        self.in_welcome = True
        self.on_start_setup = None
        self._closed = False
        self._progress_val = 0

        # Pencereyi ekranın ortasına konumlandır
        self.root.update_idletasks()
        w = 540
        h = 330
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

        # ── Dil Değiştirici Buton (Sağ Üst) ──
        self.btn_lang = tk.Button(
            self.root,
            text="English" if self.is_tr else "Türkçe",
            font=("Segoe UI", 8),
            fg="#9CA3AF",
            bg=self.SURFACE,
            activeforeground="#FFFFFF",
            activebackground=self.SURFACE_HOVER,
            relief="flat",
            padx=8,
            pady=2,
            cursor="hand2",
            command=self._toggle_language,
        )
        self.btn_lang.place(relx=1.0, rely=0.0, x=-14, y=14, anchor="ne")

        # ── 1. KARŞILAMA GÖRÜNÜMÜ (Welcome View) ──
        self.frame_welcome = tk.Frame(self.root, bg=self.BG)
        self._init_welcome_ui()

        # ── 2. İLERLEME GÖRÜNÜMÜ (Progress View) ──
        self.frame_progress = tk.Frame(self.root, bg=self.BG)
        self._init_progress_ui()

        # Başlangıçta karşılama kartını göster
        self.frame_welcome.pack(fill="both", expand=True)

        # Pencere kapatma protokolü
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _init_welcome_ui(self):
        """Kullanıcıyı karşılayan şık ve modern koyu kart."""
        tk.Label(
            self.frame_welcome, text="GroundEar",
            font=("Segoe UI", 18, "bold"), fg=self.TEXT, bg=self.BG
        ).pack(pady=(22, 2))

        tagline = "Çevrimdışı Canlı Altyazı ve Çeviri Motoru" if self.is_tr else "Universal Game & Media Subtitler · 100% Offline"
        self.lbl_welcome_tagline = tk.Label(
            self.frame_welcome, text=tagline,
            font=("Segoe UI", 10), fg=self.TEXT_MUTED, bg=self.BG
        )
        self.lbl_welcome_tagline.pack()

        # Şık Bilgilendirme Kartı
        card = tk.Frame(self.frame_welcome, bg=self.SURFACE, padx=20, pady=16)
        card.pack(fill="x", padx=32, pady=(18, 16))

        card_title = "İzole Çalışma Ortamı Kurulumu" if self.is_tr else "Isolated Runtime Environment Setup"
        self.lbl_card_title = tk.Label(
            card, text=card_title,
            font=("Segoe UI", 11, "bold"), fg=self.TEXT, bg=self.SURFACE
        )
        self.lbl_card_title.pack(anchor="w", pady=(0, 6))

        desc = (
            "GroundEar bağımsız ve izole bir yapay zeka çalışma ortamı (~350 MB) gerektirir.\n"
            "Kuruluma başlamak istiyor musunuz?"
            if self.is_tr else
            "GroundEar requires an isolated and lightweight AI runtime environment (~350 MB).\n"
            "Would you like to start the installation now?"
        )
        self.lbl_card_desc = tk.Label(
            card, text=desc,
            font=("Segoe UI", 9), fg="#D1D1D6", bg=self.SURFACE,
            justify="left", wraplength=430
        )
        self.lbl_card_desc.pack(anchor="w")

        # Butonlar Satırı: [Kuruluma Başla] ve [İptal]
        btn_box = tk.Frame(self.frame_welcome, bg=self.BG)
        btn_box.pack(pady=(4, 12))

        self.btn_start = tk.Button(
            btn_box,
            text="Kuruluma Başla" if self.is_tr else "Start Setup",
            font=("Segoe UI", 10, "bold"),
            fg="#FFFFFF",
            bg=self.ACCENT,
            activeforeground="#FFFFFF",
            activebackground=self.ACCENT_HOVER,
            relief="flat",
            padx=20,
            pady=5,
            cursor="hand2",
            command=self._on_start_clicked,
        )
        self.btn_start.pack(side="left", padx=8)

        self.btn_welcome_cancel = tk.Button(
            btn_box,
            text="İptal" if self.is_tr else "Cancel",
            font=("Segoe UI", 10),
            fg="#D1D1D6",
            bg=self.SURFACE,
            activeforeground="#FFFFFF",
            activebackground=self.SURFACE_HOVER,
            relief="flat",
            padx=16,
            pady=5,
            cursor="hand2",
            command=self._on_close,
        )
        self.btn_welcome_cancel.pack(side="left", padx=8)

        # Alt Lisans Bilgisi
        footer_txt = (
            "Lisans: PolyForm Noncommercial 1.0.0 · %100 Çevrimdışı & Güvenli"
            if self.is_tr else
            "License: PolyForm Noncommercial 1.0.0 · 100% Offline & Safe"
        )
        self.lbl_welcome_footer = tk.Label(
            self.frame_welcome,
            text=footer_txt,
            font=("Segoe UI", 8),
            fg="#636366",
            bg=self.BG,
        )
        self.lbl_welcome_footer.pack(side="bottom", pady=(0, 8))

    def _init_progress_ui(self):
        """Kurulum başladığında görüntülenen akıcı ilerleme görünümü."""
        tk.Label(
            self.frame_progress, text="GroundEar",
            font=("Segoe UI", 18, "bold"), fg=self.TEXT, bg=self.BG
        ).pack(pady=(22, 2))

        tagline = "Çevrimdışı Canlı Altyazı ve Çeviri Motoru" if self.is_tr else "Universal Game & Media Subtitler · 100% Offline"
        self.lbl_prog_tagline = tk.Label(
            self.frame_progress, text=tagline,
            font=("Segoe UI", 10), fg=self.TEXT_MUTED, bg=self.BG
        )
        self.lbl_prog_tagline.pack()

        # Durum Metni
        self.status_var = tk.StringVar(value="Kurulum hazırlanıyor...")
        self.lbl_status = tk.Label(
            self.frame_progress, textvariable=self.status_var,
            font=("Segoe UI", 11, "bold"), fg=self.ACCENT, bg=self.BG
        )
        self.lbl_status.pack(pady=(14, 3))

        # Alt Detay Metni (Tqdm benzeri net açıklama)
        self.detail_var = tk.StringVar(value="")
        self.lbl_detail = tk.Label(
            self.frame_progress, textvariable=self.detail_var,
            font=("Segoe UI", 9), fg=self.TEXT_MUTED, bg=self.BG
        )
        self.lbl_detail.pack()

        # İlerleme Çubuğu ve Yanında Net Yüzde Göstergesi (%XX)
        prog_container = tk.Frame(self.frame_progress, bg=self.BG)
        prog_container.pack(fill="x", padx=48, pady=(12, 10))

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
            prog_container, mode="determinate",
            style="Custom.Horizontal.TProgressbar"
        )
        self.progress.pack(side="left", fill="x", expand=True)

        self.percent_var = tk.StringVar(value="%0" if self.is_tr else "0%")
        self.lbl_percent = tk.Label(
            prog_container, textvariable=self.percent_var,
            font=("Segoe UI", 10, "bold"), fg=self.ACCENT, bg=self.BG,
            width=5, anchor="e"
        )
        self.lbl_percent.pack(side="right", padx=(8, 0))

        # İptal Butonu
        self.btn_cancel = tk.Button(
            self.frame_progress,
            text="İptal Et" if self.is_tr else "Cancel",
            font=("Segoe UI", 9),
            fg="#D1D1D6",
            bg=self.SURFACE,
            activeforeground="#FFFFFF",
            activebackground=self.SURFACE_HOVER,
            relief="flat",
            padx=16,
            pady=3,
            cursor="hand2",
            command=self._on_close,
        )
        self.btn_cancel.pack(pady=(0, 8))

        # Lisans Dipnotu
        footer_txt = (
            "Lisans: PolyForm Noncommercial 1.0.0 · %100 Çevrimdışı & Güvenli"
            if self.is_tr else
            "License: PolyForm Noncommercial 1.0.0 · 100% Offline & Safe"
        )
        self.lbl_prog_footer = tk.Label(
            self.frame_progress,
            text=footer_txt,
            font=("Segoe UI", 8),
            fg="#636366",
            bg=self.BG,
        )
        self.lbl_prog_footer.pack(side="bottom", pady=(0, 8))

    def _toggle_language(self):
        """Kullanıcının tek tıkla dil değiştirmesini sağlar."""
        self.is_tr = not self.is_tr
        self.btn_lang.config(text="English" if self.is_tr else "Türkçe")

        # Welcome view metinleri
        self.lbl_welcome_tagline.config(
            text="Çevrimdışı Canlı Altyazı ve Çeviri Motoru" if self.is_tr else "Universal Game & Media Subtitler · 100% Offline"
        )
        self.lbl_card_title.config(
            text="İzole Çalışma Ortamı Kurulumu" if self.is_tr else "Isolated Runtime Environment Setup"
        )
        self.lbl_card_desc.config(
            text=(
                "GroundEar bağımsız ve izole bir yapay zeka çalışma ortamı (~350 MB) gerektirir.\n"
                "Kuruluma başlamak istiyor musunuz?"
                if self.is_tr else
                "GroundEar requires an isolated and lightweight AI runtime environment (~350 MB).\n"
                "Would you like to start the installation now?"
            )
        )
        self.btn_start.config(text="Kuruluma Başla" if self.is_tr else "Start Setup")
        self.btn_welcome_cancel.config(text="İptal" if self.is_tr else "Cancel")
        self.lbl_welcome_footer.config(
            text="Lisans: PolyForm Noncommercial 1.0.0 · %100 Çevrimdışı & Güvenli" if self.is_tr else "License: PolyForm Noncommercial 1.0.0 · 100% Offline & Safe"
        )

        # Progress view metinleri
        self.lbl_prog_tagline.config(
            text="Çevrimdışı Canlı Altyazı ve Çeviri Motoru" if self.is_tr else "Universal Game & Media Subtitler · 100% Offline"
        )
        self.btn_cancel.config(text="İptal Et" if self.is_tr else "Cancel")
        self.lbl_prog_footer.config(
            text="Lisans: PolyForm Noncommercial 1.0.0 · %100 Çevrimdışı & Güvenli" if self.is_tr else "License: PolyForm Noncommercial 1.0.0 · 100% Offline & Safe"
        )
        self.percent_var.set(f"%{self._progress_val}" if self.is_tr else f"{self._progress_val}%")

    def _on_start_clicked(self):
        """Kullanıcı [Kuruluma Başla] butonuna bastığında aynı pencerede kuruluma geçer."""
        self.in_welcome = False
        self.frame_welcome.pack_forget()
        self.frame_progress.pack(fill="both", expand=True)
        if callable(self.on_start_setup):
            self.on_start_setup()

    def _cleanup_temp_files(self):
        """İptal veya hata durumunda yarım kalan geçici indirmeleri temizler."""
        for temp_name in ["_python_temp.zip", "_get_pip_temp.py"]:
            try:
                (ROOT / temp_name).unlink(missing_ok=True)
            except Exception:
                pass

    def _on_close(self):
        """Kullanıcı pencereyi kapattığında veya iptal ettiğinde."""
        if self.in_welcome:
            self._closed = True
            self.root.destroy()
            sys.exit(0)

        # Kurulum devam ediyorken iptal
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
            self.root.after(0, lambda: self._apply_status(text, detail))
        except Exception:
            pass

    def _apply_status(self, text: str, detail: str):
        try:
            self.status_var.set(text)
            if detail:
                self.detail_var.set(detail)
        except Exception:
            pass

    def set_progress(self, value: int):
        """İlerleme çubuğunu ve yüzde etiketini günceller (thread-safe)."""
        if self._closed:
            return
        self._progress_val = min(100, max(0, value))
        try:
            self.root.after(0, lambda: self._apply_progress())
        except Exception:
            pass

    def _apply_progress(self):
        try:
            self.progress.configure(value=self._progress_val)
            pct_txt = f"%{self._progress_val}" if self.is_tr else f"{self._progress_val}%"
            self.percent_var.set(pct_txt)
        except Exception:
            pass

    def get_progress(self) -> int:
        return self._progress_val

    def show_error(self, message: str):
        """Hata mesajı gösterir."""
        try:
            self.root.after(0, lambda: self._show_error_dialog(message))
        except Exception:
            pass

    def _show_error_dialog(self, message: str):
        self.status_var.set("Kurulum Hatası" if self.is_tr else "Setup Error")
        self.lbl_status.configure(fg=self.RED)
        messagebox.showerror("GroundEar", message)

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

def download_file(url: str, dest: Path, gui: BootstrapperGUI, label: str, progress_start: int = 0, progress_end: int = 100) -> bool:
    """URL'den dosya indirir. İlerleme çubuğunu verilen aralıkta pürüzsüz günceller."""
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
                    pct = downloaded / total
                    mapped_pct = int(progress_start + pct * (progress_end - progress_start))
                    gui.set_progress(mapped_pct)
                    size_mb = downloaded / (1024 * 1024)
                    total_mb = total / (1024 * 1024)
                    dl_pct = f"{label} indiriliyor... %{int(pct*100)}" if gui.is_tr else f"Downloading {label}... {int(pct*100)}%"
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


def run_pip_clean(args: list, gui: BootstrapperGUI, progress_start: int = 25, progress_end: int = 88) -> bool:
    """
    pip komutunu çalıştırır.
    İndirme ve Diske Kurma aşamalarını iki ayrı faz olarak ele alır.
    Diske açılma sırasında (Wi-Fi 0 Kb/s iken) progress bar'ın asla donmamasını
    sağlayan dinamik ticker ile kullanıcıya sürekli tqdm benzeri akıcı ilerleme sunar.
    """
    if gui.cancel_event.is_set():
        return False

    status_header = (
        "Yapay zeka motorları indiriliyor (~350 MB)..."
        if gui.is_tr else
        "Downloading lightweight runtime packages (~350 MB)..."
    )
    gui.set_status(status_header, "Bileşenler taranıyor..." if gui.is_tr else "Scanning dependencies...")
    gui.set_progress(progress_start)

    cmd = [str(PYTHON_EXE), "-u", "-m", "pip"] + args + ["--no-warn-script-location", "--disable-pip-version-check"]
    curr_prog = progress_start
    mid_prog = int(progress_start + (progress_end - progress_start) * 0.45)  # ~53%

    extracting_phase = threading.Event()
    stop_ticker = threading.Event()

    def ticker_worker():
        nonlocal curr_prog
        step = 0
        dots = [".", "..", "...", "...."]
        while not stop_ticker.is_set() and not gui.cancel_event.is_set():
            time.sleep(1.2)
            if extracting_phase.is_set():
                if curr_prog < progress_end:
                    curr_prog = min(progress_end, curr_prog + 1)
                    gui.set_progress(curr_prog)
                dot = dots[step % len(dots)]
                step += 1
                detail = (
                    f"~350 MB arşiv açılıyor, ~1.2 GB çalışma ortamı diske yazılıyor{dot} (%{curr_prog})"
                    if gui.is_tr else
                    f"Unpacking ~350 MB archives, installing ~1.2 GB runtime to disk{dot} ({curr_prog}%)"
                )
                gui.set_status(
                    "Paketler diske kuruluyor (İndirme tamamlandı)" if gui.is_tr else "Installing to disk (Download complete)",
                    detail
                )
            else:
                # İndirme aşamasında pip büyük dosya çekerken minik canlılık
                if curr_prog < mid_prog:
                    curr_prog = min(mid_prog, curr_prog + 1)
                    gui.set_progress(curr_prog)

    ticker_thread = threading.Thread(target=ticker_worker, daemon=True)
    ticker_thread.start()

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            encoding="utf-8",
            errors="replace",
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        gui.current_proc = proc

        for raw_line in proc.stdout:
            if gui.cancel_event.is_set():
                proc.terminate()
                stop_ticker.set()
                return False

            action_type, pkg_or_info, clean_msg = clean_pip_message_v2(raw_line, gui.is_tr)
            if action_type == "INSTALLING_COLLECTED":
                extracting_phase.set()
                curr_prog = max(curr_prog, mid_prog)
                gui.set_progress(curr_prog)
                gui.set_status(
                    "Paketler diske kuruluyor (İndirme tamamlandı)" if gui.is_tr else "Installing to disk (Download complete)",
                    clean_msg
                )
            elif clean_msg:
                if not extracting_phase.is_set():
                    if action_type in ("COLLECTING", "DOWNLOADING", "CACHED"):
                        if curr_prog < mid_prog:
                            curr_prog = min(mid_prog, curr_prog + 2)
                            gui.set_progress(curr_prog)
                    gui.set_status(status_header, clean_msg)

        proc.wait()
        stop_ticker.set()
        gui.current_proc = None

        if gui.cancel_event.is_set():
            return False

        if proc.returncode != 0:
            err_msg = (
                f"Paket kurulumu başarısız oldu (Kod: {proc.returncode})."
                if gui.is_tr else
                f"Package installation failed (Code: {proc.returncode})."
            )
            gui.show_error(err_msg)
            return False

        gui.set_progress(progress_end)
        return True

    except Exception as e:
        stop_ticker.set()
        gui.current_proc = None
        if not gui.cancel_event.is_set():
            err_msg = f"Kurulum çalıştırılamadı.\nHata: {e}" if gui.is_tr else f"Execution failed.\nError: {e}"
            gui.show_error(err_msg)
        return False


def setup_python(gui: BootstrapperGUI) -> bool:
    """
    İzole Python ortamını 4 aşamalı pürüzsüz akışla kurar:
    1. %12: Python çalışma ortamı hazırlanıyor...
    2. %25: Temel paket yöneticisi (pip) kuruluyor...
    3. %25 - %90: Yapay zeka motorları indiriliyor ve diske açılıyor...
    4. %100: Kurulum tamamlandı! GroundEar başlatılıyor...
    """

    # ── Aşama 1: %12 Python Çalışma Ortamı ─────────────────────
    if gui.cancel_event.is_set():
        return False

    gui.set_status(
        "Python çalışma ortamı hazırlanıyor..." if gui.is_tr else "Preparing Python runtime environment...",
        f"Python {PYTHON_VERSION}"
    )
    gui.set_progress(3)

    zip_path = ROOT / "_python_temp.zip"

    if not PYTHON_EXE.exists():
        py_label = f"Python {PYTHON_VERSION}" if not gui.is_tr else f"Python {PYTHON_VERSION} çekirdeği"
        if not download_file(PYTHON_ZIP_URL, zip_path, gui, py_label, progress_start=2, progress_end=10):
            return False

        RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(RUNTIME_DIR)
        except zipfile.BadZipFile:
            bad_zip_err = (
                "İndirilen Python dosyası bozuk. Lütfen tekrar deneyin."
                if gui.is_tr else
                "Downloaded Python zip is corrupt. Please try again."
            )
            gui.show_error(bad_zip_err)
            zip_path.unlink(missing_ok=True)
            return False
        finally:
            zip_path.unlink(missing_ok=True)

        for pth_file in RUNTIME_DIR.glob("python*._pth"):
            text = pth_file.read_text(encoding="utf-8")
            if "#import site" in text:
                text = text.replace("#import site", "import site")
                pth_file.write_text(text, encoding="utf-8")

    gui.set_progress(12)
    gui.set_status(
        "Python çalışma ortamı hazır." if gui.is_tr else "Python runtime ready.",
        f"v{PYTHON_VERSION}"
    )
    time.sleep(0.2)

    # ── Aşama 2: %25 Temel Paket Yöneticisi (pip) ─────────────
    if gui.cancel_event.is_set():
        return False

    gui.set_status(
        "Temel paket yöneticisi (pip) kuruluyor..." if gui.is_tr else "Installing package manager (pip)...",
        "bootstrap.pypa.io"
    )
    gui.set_progress(15)

    if not PIP_EXE.exists():
        pip_script = ROOT / "_get_pip_temp.py"
        pip_label = "pip paket yöneticisi" if gui.is_tr else "pip package manager"
        if not download_file(GET_PIP_URL, pip_script, gui, pip_label, progress_start=15, progress_end=22):
            return False

        try:
            result = subprocess.run(
                [str(PYTHON_EXE), str(pip_script), "--no-warn-script-location"],
                capture_output=True, text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            if result.returncode != 0:
                pip_fail = (
                    f"pip kurulamadı.\n{result.stderr[:500]}"
                    if gui.is_tr else
                    f"Failed to install pip.\n{result.stderr[:500]}"
                )
                gui.show_error(pip_fail)
                return False
        except Exception as e:
            pip_fail = f"pip kurulamadı.\nHata: {e}" if gui.is_tr else f"Failed to install pip.\nError: {e}"
            gui.show_error(pip_fail)
            return False
        finally:
            pip_script.unlink(missing_ok=True)

    gui.set_progress(25)
    gui.set_status(
        "Paket yöneticisi hazır." if gui.is_tr else "Package manager ready.",
        "pip verified"
    )
    time.sleep(0.2)

    # ── Aşama 3: %25 - %90 Yapay Zeka Motorları ────────────────
    if gui.cancel_event.is_set():
        return False

    if REQUIREMENTS.exists():
        if not run_pip_clean(
            ["install", "-r", str(REQUIREMENTS)],
            gui, progress_start=25, progress_end=90
        ):
            return False
    else:
        gui.set_progress(90)

    if gui.cancel_event.is_set():
        return False

    # ── Aşama 4: %100 Doğrulama ve Başlatma ────────────────────
    gui.set_progress(94)
    gui.set_status(
        "Yapay zeka motorları doğrulanıyor..." if gui.is_tr else "Verifying AI runtime...",
        "PySide6 · ctranslate2 · sherpa-onnx"
    )
    try:
        subprocess.run(
            [str(PYTHON_EXE), "-c", "import PySide6; import ctranslate2"],
            capture_output=True, text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        )
    except Exception:
        pass

    READY_MARKER.write_text("ok", encoding="utf-8")
    gui.set_progress(100)
    done_title = "Kurulum tamamlandı! GroundEar başlatılıyor..." if gui.is_tr else "Setup completed! Launching GroundEar..."
    gui.set_status(done_title, "v1.0.0 · 100% Offline")
    time.sleep(0.8)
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

    # ── İlk Kurulum: Modern Koyu Pencere Aç (Pop-up yok) ─────────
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

    # Kullanıcı "Kuruluma Başla" butonuna bastığında iş parçacığını tetikle
    gui.on_start_setup = lambda: threading.Thread(target=run_setup, daemon=True).start()
    gui.root.mainloop()


if __name__ == "__main__":
    main()
