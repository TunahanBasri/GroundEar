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
tag = "v1.1.0"

release_body = """## 🎮 GroundEar v1.1.0 — Sinematik Oyun Modu, Neon Renk Paleti ve Akıllı Boyutlandırma

Bu sürüm, oyun deneyimini kesintisiz hale getiren **Sinematik Oyun Modu**, ekran boyutu özelleştirmeleri, **Zero-Squeeze** dikey sıkışma önleme motoru ve bağımsız **Neon Altyazı Renk Paleti** ile birlikte geliyor!

### 🌟 Yeni Özellikler & İyileştirmeler

- 🎮 **Sinematik Oyun Modu (Cinematic Game Mode):**
  - Altyazı penceresinin üst durum ve kontrol çubuğunu gizler; ekranda sadece saf çeviri altyazısının görünmesini sağlar.
  - Altyazı üzerine **sağ tıklayarak** veya Kontrol Masası Görünüm sekmesinden anında açılıp kapatılabilir.
  - Çift yönlü canlı senkronizasyon ile tam uyumlu çalışır.

- 🖱️ **Fareyle Serbest Boyutlandırma (QSizeGrip & Edge Drag):**
  - Altyazı penceresi sağ alt köşedeki boyuttacıdan veya sağ/alt kenarlardan fareyle tutularak serbestçe yeniden boyutlandırılabilir.
  - Seçilen yazı tipine (font size) göre güvenli minimum boyutlar dinamik olarak hesaplanır.
  - Ayarlanan pencere boyutları ve konumu oturumlar arasında otomatik olarak korunur.

- ⚡ **Zero-Squeeze Dikey Sıkışma Önleme:**
  - Yapay zeka uzun veya çok satırlı cümleler çevirdiğinde, pencere font metriklerine göre gereken dikey yüksekliği anlık olarak hesaplar ve aşağı doğru yumuşakça genişler.
  - Cümle tamamlanıp temizlendiğinde pencere kullanıcının kaydettiği varsayılan yüksekliğe geri döner.

- 🎨 **Bağımsız Neon Altyazı Paleti & Opaklık:**
  - **1. Altyazı (Aktif Çeviri):** Beyaz, Cyber Cyan (`#00F5FF`), Electric Yellow (`#FFE600`), Neon Lime (`#39FF14`), Cyber Pink (`#FF2A85`) ve Özel Renk Seçici (QColorDialog) + Bağımsız Opaklık Ayarı (%20 - %100, varsayılan %100).
  - **2. Altyazı (Üste Kayan / Smart Roll):** Aynı neon renk seçenekleri + Bağımsız Opaklık Ayarı (%20 - %100, varsayılan %60).
  - Kontrol Masası Görünüm sekmesi dikey kaydırmalı (scrollable) modern kart mimarisine geçirildi.

- 🖱️ **Modern Sağ Tık Bağlam Menüsü (Context Menu):**
  - Kontrol Masasını Aç
  - Sinematik Oyun Modu (Aç/Kapat)
  - Tıklama Geçirgenliği (Oyun Kilidi)
  - Altyazıyı Temizle
  - Altyazıyı Gizle

---
**Kurulum (Windows):** `GroundEar-v1.1.0-Windows.zip` dosyasını indirip dilediğiniz bir klasöre çıkartın ve `GroundEar.exe`yi çalıştırın.
"""

release_payload = {
    "tag_name": tag,
    "target_commitish": "main",
    "name": "GroundEar v1.1.0 — Sinematik Oyun Modu, Neon Altyazı Paleti & Zero-Squeeze",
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
    ROOT / "releases" / "GroundEar-v1.1.0-Windows.zip",
    ROOT / "releases" / "GroundEar-v1.1.0-Linux.zip",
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
