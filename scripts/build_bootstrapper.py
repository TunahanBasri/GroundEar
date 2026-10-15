"""
GroundEar :: Bootstrapper Derleyici
bootstrapper.py'yi PyInstaller ile küçük (~10-15 MB) bir .exe'ye derler.

Kullanım:
    python scripts/build_bootstrapper.py

Çıktı:
    dist/GroundEar.exe
"""
import subprocess
import sys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOTSTRAPPER = ROOT / "scripts" / "bootstrapper.py"
ICON = ROOT / "app_icon.ico"
OUTPUT_NAME = "GroundEar"


def build():
    """PyInstaller ile bootstrapper'ı derler."""

    # PyInstaller kurulu mu kontrol et
    try:
        import PyInstaller
    except ImportError:
        print("[*] PyInstaller kuruluyor...")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "pyinstaller"],
            check=True
        )

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",          # Tek dosya .exe
        "--noconsole",        # Konsol penceresi açma (tkinter GUI yeterli)
        "--clean",            # Önceki derleme artıklarını temizle
        "--name", OUTPUT_NAME,
    ]

    # Simge varsa ekle
    if ICON.exists():
        cmd.extend(["--icon", str(ICON)])

    # Derleme metadatası (Windows Dosya Bilgisi)
    try:
        cmd.extend([
            "--add-data", f"{str(ICON)};.",
        ])
    except Exception:
        pass

    cmd.append(str(BOOTSTRAPPER))

    print("=" * 60)
    print(f"  GroundEar Bootstrapper Derleniyor...")
    print(f"  Kaynak: {BOOTSTRAPPER}")
    print(f"  Çıktı:  dist/{OUTPUT_NAME}.exe")
    print("=" * 60)

    result = subprocess.run(cmd, cwd=str(ROOT))

    if result.returncode == 0:
        exe_path = ROOT / "dist" / f"{OUTPUT_NAME}.exe"
        if exe_path.exists():
            # Ana kök dizine de kopyala
            root_exe = ROOT / f"{OUTPUT_NAME}.exe"
            try:
                import shutil
                shutil.copy2(exe_path, root_exe)
                print(f"  Kök dizine kopyalandı: {root_exe}")
            except Exception as e:
                print(f"  [UYARI] Kök dizine kopyalanamadı: {e}")

            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print()
            print("=" * 60)
            print(f"  Başarılı! {OUTPUT_NAME}.exe oluşturuldu.")
            print(f"  Konum: {exe_path}")
            print(f"  Boyut: {size_mb:.1f} MB")
            print("=" * 60)
        else:
            print("[HATA] .exe dosyası bulunamadı!")
            sys.exit(1)
    else:
        print(f"[HATA] PyInstaller hata kodu: {result.returncode}")
        sys.exit(1)


if __name__ == "__main__":
    build()
