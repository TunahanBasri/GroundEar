# 🐧 GroundEar :: Linux Kurulum ve Çalıştırma Kılavuzu

> **%100 Çevrimdışı · Yerel AI · Sıfır Bulut Bağımlılığı · Düşük Gecikme**  
> Desteklenen Dağıtımlar: **CachyOS**, **Arch Linux**, **Ubuntu 22.04+**, **Fedora**, **Debian**

---

## 🏗️ Linux Mimarisi ve Donanım Bütçesi

GroundEar, Linux altında kısıtlı VRAM (4 GB NVIDIA Laptop GPU'ları) bütçesinde bile sıfır gecikmeli ses tanıma ve nöral makine çevirisi sunmak üzere asimetrik işleme mimarisiyle tasarlanmıştır:

| Bileşen | Kullanılan Motor | Donanım Dağılımı | VRAM Kullanımı | Gecikme |
| :--- | :--- | :--- | :---: | :---: |
| **STT (Ses Tanıma)** | Alibaba SenseVoice / Paraformer | CPU (4 Çekirdek) | **0 MB** | ~115 ms |
| **MT - Hızlı Mod** | Meta NLLB-200 1.3B INT8 | GPU (NVIDIA CUDA) | **~1.5 GB** | ~60 ms |
| **MT - Edebi Mod** | Google MADLAD-400 3B INT8 | GPU (NVIDIA CUDA) | **~3.2 GB** | ~200 ms |
| **VAD (Ses Aktivite)** | RMS Akustik Enerji Algoritması | CPU Native | **0 MB** | ~0.2 ms |
| **Ses Yakalama** | PipeWire Native / PulseAudio Loopback | Ses Sunucusu | **0 MB** | < 5 ms |
| **Arayüz (UI)** | PySide6 Frameless Transparent Overlay | GPU / X11 / Wayland | **~45 MB** | 60 FPS |

---

## ⚡ 1. Kurulum Adımları

Terminali açın ve proje dizininde sanal ortamınızı oluşturun:

```bash
# 1. Sanal ortamı kurun ve aktif edin
python3 -m venv .venv
source .venv/bin/activate

# 2. Bağımlılıkları yükleyin
pip install -r requirements.txt
```

> 💡 **İpucu:** CachyOS ve Arch Linux kullanıcıları için PipeWire ve PortAudio kütüphaneleri sistemde varsayılan gelir. Ubuntu/Debian kullanıyorsanız `sudo apt install libportaudio2` gerekebilir.

---

## 💻 2. Çalıştırma

```bash
# Sanal ortamı aktif edin
source .venv/bin/activate

# Arayüzlü (PySide6 / Qt6 Şeffaf HUD) başlatın
python src/main.py

# CLI / Terminal modunda başlatmak için:
python src/main.py --cli
```

---

## 🔊 3. PipeWire & Ses Yakalama Notları

- **Otomatik Loopback:** Linux sürücüsü PipeWire ve PulseAudio monitör çıkışlarını otomatik olarak tespit eder.
- **Wayland Desteği:** Wayland masaüstlerinde şeffaf overlay için `QT_QPA_PLATFORM=wayland;xcb` çevre değişkeni sistem tarafından otomatik ayarlanır.

---

## 🖥️ 4. Linux Pencere Yöneticileri (Wayland / X11) ve Tıklama Geçirgenliği (Click-Through)

Windows üzerinde tıklama geçirgenliği (Click-Through) doğrudan `win32gui` (`ctypes.windll.user32`) aracılığıyla `WS_EX_TRANSPARENT | WS_EX_LAYERED` bayraklarıyla işletim sistemi çekirdeği düzeyinde sağlanır.

Linux tarafında ise pencere yönetimi ve güvenlik modeli tamamen kullanılan **Compositor / Display Server** mimarisine bağlıdır:

1. **X11 Ortamı:**
   - X11 altında `Qt.WindowTransparentForInput` bayrağı ve `XShape` / `XFixes` uzantıları fare girdilerinin arkadaki pencereye geçmesini kusursuz biçimde destekler.
2. **Wayland Ortamı (KWin, Mutter, Hyprland, Sway):**
   - Wayland'ın katı güvenlik izolasyonu gereği, bağımsız bir pencerenin diğer pencerelere ait global tuş vuruşlarını dinlemesi veya masaüstünün tamamında keyfi girdi geçirgenliği uygulaması standart XDG protokollerinde kısıtlıdır.
   - **Tavsiye Edilen Yapılandırma:** Hyprland veya Sway gibi tiling yöneticilerde `windowrule = nofocus,^(GroundEar)$` veya `pin` kuralları tanımlanabilir.
   - **Oyun Modu:** Oyunlarınızı **Borderless Windowed** veya yerel Wayland modunda çalıştırarak overlay katmanının her zaman üstte kalmasını sağlayabilirsiniz.

---

## 📜 Lisans ve Kullanım Koşulları

GroundEar, **PolyForm Noncommercial License 1.0.0** ile korunmaktadır — **Kaynağı Görüntülenebilir (Source-Available) Topluluk Sürümü**.  
Yalnızca kişisel, eğitim ve ticari olmayan amaçlarla kullanılabilir. Ticari kullanım ve lisanslama için [`LICENSE`](../LICENSE) belgesini inceleyin.
