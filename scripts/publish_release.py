import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent

# 1. Get credentials via git credential helper
proc = subprocess.run(
    ["git", "credential", "fill"],
    input="protocol=https\nhost=github.com\n",
    capture_output=True,
    text=True,
)
token = dict(line.split("=", 1) for line in proc.stdout.splitlines() if "=" in line).get("password")
if not token:
    print("GitHub token bulunamadı!")
    sys.exit(1)

repo = "TunahanBasri/GroundEar"
tag = "v1.2.0"

release_body = """## 🚀 GroundEar v1.2.0 — Canlı Ses Hattı, 48kHz Resampler, Silero VAD v5 ve Utterance Assembler Büyük Revizyonu

Bu sürüm; saha testleri, oyun içi gerçek diyaloglar ve video akışları üzerinde gerçekleştirilen kapsamlı testler neticesinde **Ses Boru Hattı (Audio Pipeline)**, **Ses Aktivite Tespiti (VAD)** ve **Altyazı Arayüzü (HUD)** mimarilerinde devrim niteliğinde iyileştirmeler içerir!

### 🌟 Yeni Özellikler & Mimari İyileştirmeler

- 🎛️ **48kHz WASAPI Resampler Onarımı:**
  - Donanım mikserinden (WASAPI Loopback) gelen 48.000 Hz ses akışının Silero VAD'a 3x frekans kaymasıyla gitmesi ve VAD'ın konuşmayı yutması tamamen engellendi.
  - `PolyphaseResampler` ile ses doğrudan ve kayıpsız olarak 16.000 Hz'e indirgenerek VAD'a ve STT motoruna tertemiz aktarılıyor.

- 🧠 **Silero VAD v5 (sherpa-onnx Saf C++ ONNX):**
  - 2.5 GB PyTorch bağımlılığı yerine saf C++ ONNX motoru (`sherpa-onnx`) ile sıfır gecikmeli ses aktivite tespiti sağlandı.
  - CPU üzerinde **0 MB GPU VRAM** tüketerek RTX 3050 Ti ekran kartını tamamen oyun grafiklerine ve çeviri modellerine serbest bıraktı.

- ⚡ **Utterance Assembler & Sıfır Gecikme Kuyruğu:**
  - Konuşmacının kısa nefes alma anlarında cümlenin zamansız parçalanması engellendi.
  - 0.25s alt süre eşiği ve 0.75s sessizlik toleransı optimize edildi; konuşma biter bitmez altyazı anında ekrana düşürülüyor.

- 🔒 **HUD Sabitleme & Pencere Kilidi İyileştirmeleri:**
  - Altyazı penceresinin oyun esnasında yanlışlıkla tıklanmasını engelleyen kalıcı kilit banner'ı ve tek tıkla kilit açma/kapama mekanizması eklendi.
  - Bağımsız çift katmanlı altyazı (Smart Roll) ve modern neon koyu tema geliştirmeleri tamamlandı.

---
**Kurulum (Windows):** `GroundEar-v1.2.0-Windows.zip` dosyasını indirip dilediğiniz bir klasöre çıkartın ve `GroundEar.exe`yi çalıştırın.
**Kurulum (Linux):** `GroundEar-v1.2.0-Linux.zip` dosyasını indirip çıkartın ve `GroundEar.sh` ile başlatın.
"""

release_payload = {
    "tag_name": tag,
    "target_commitish": "main",
    "name": "GroundEar v1.2.0 — Canlı Ses Hattı, 48kHz Resampler, Silero VAD v5 & Utterance Assembler",
    "body": release_body,
    "draft": False,
    "prerelease": False,
}

req = urllib.request.Request(
    f"https://api.github.com/repos/{repo}/releases",
    data=json.dumps(release_payload).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {token}",
        "User-Agent": "GroundEar-Release-Script",
        "Accept": "application/vnd.github.v3+json",
        "Content-Type": "application/json",
    },
    method="POST",
)

try:
    with urllib.request.urlopen(req) as resp:
        rel_data = json.loads(resp.read().decode("utf-8"))
        print(f"Release oluşturuldu! ID: {rel_data.get('id')}")
        print(f"URL: {rel_data.get('html_url')}")
        upload_url_template = rel_data.get("upload_url")
        upload_base = upload_url_template.split("{")[0]
except urllib.error.HTTPError as e:
    err_body = e.read().decode()
    print("Release oluşturma yanıtı:", e.code, err_body)
    if "already_exists" in err_body:
        fetch_req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/releases/tags/{tag}",
            headers={
                "Authorization": f"Bearer {token}",
                "User-Agent": "GroundEar-Release-Script",
                "Accept": "application/vnd.github.v3+json",
            },
        )
        with urllib.request.urlopen(fetch_req) as fresp:
            rel_data = json.loads(fresp.read().decode("utf-8"))
            upload_base = rel_data.get("upload_url").split("{")[0]
            print(f"Mevcut release ID: {rel_data.get('id')}")
    else:
        sys.exit(1)

existing_assets = {a.get("name"): a.get("id") for a in rel_data.get("assets", [])}

assets_to_upload = [
    ROOT / "releases" / "GroundEar-v1.2.0-Windows.zip",
    ROOT / "releases" / "GroundEar-v1.2.0-Linux.zip",
]

for asset_path in assets_to_upload:
    if not asset_path.exists():
        print(f"Dosya bulunamadı: {asset_path}")
        continue
    filename = asset_path.name
    
    # Eğer önceden yüklenmişse önce sil
    if filename in existing_assets:
        old_id = existing_assets[filename]
        print(f"Eski {filename} varlığı siliniyor (ID: {old_id})...")
        del_req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/releases/assets/{old_id}",
            headers={
                "Authorization": f"Bearer {token}",
                "User-Agent": "GroundEar-Release-Script",
                "Accept": "application/vnd.github.v3+json",
            },
            method="DELETE",
        )
        try:
            with urllib.request.urlopen(del_req):
                pass
            print(f"Eski {filename} başarıyla silindi.")
        except Exception as e:
            print(f"Eski dosya silinemedi: {e}")

    size = asset_path.stat().st_size
    print(f"Yükleniyor: {filename} ({size / (1024*1024):.2f} MB)...")
    with open(asset_path, "rb") as f:
        file_bytes = f.read()

    upload_url = f"{upload_base}?name={filename}"
    up_req = urllib.request.Request(
        upload_url,
        data=file_bytes,
        headers={
            "Authorization": f"Bearer {token}",
            "User-Agent": "GroundEar-Release-Script",
            "Accept": "application/vnd.github.v3+json",
            "Content-Type": "application/zip",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(up_req) as up_resp:
            asset_info = json.loads(up_resp.read().decode("utf-8"))
            print(f"Yüklendi: {filename} -> {asset_info.get('browser_download_url')}")
    except urllib.error.HTTPError as e:
        print(f"Yükleme hatası ({filename}): {e.code} {e.read().decode()}")

print("\n[BASARILI] v1.1.0 Surumu GitHub Releases uzerinde basariyla yayinlandi!")
