# 🐧 GroundEar :: Linux Kurulum ve Çalıştırma Kılavuzu

> **🌐 Languages:** [🇬🇧 English Guide](linux.md) · **🇹🇷 Türkçe Kılavuz**
>
> **%100 Çevrimdışı · Yerel AI · Sıfır Bulut Bağımlılığı · Düşük Gecikme**  
> Desteklenen Dağıtımlar: **Arch Linux / CachyOS**, **Ubuntu 22.04+**, **Fedora**, **Debian**

---

## 🏗️ Linux Mimarisi ve Donanım Bütçesi

GroundEar, Linux altında kısıtlı VRAM (4 GB NVIDIA Laptop GPU'ları) bütçesinde bile sıfır gecikmeli ses tanıma ve nöral makine çevirisi sunmak üzere asimetrik işleme mimarisiyle tasarlanmıştır:

| Bileşen | Kullanılan Motor | Donanım Dağılımı | VRAM Kullanımı | Gecikme |
| :--- | :--- | :--- | :---: | :---: |
| **STT (Ses Tanıma)** | Alibaba SenseVoice / Paraformer | CPU (4–6 P-Core) | **0 MB** | ~35–115 ms |
| **MT - Hızlı Mod** | Meta NLLB-200 1.3B INT8 | GPU (NVIDIA CUDA) | **~1.5 GB** | ~60 ms |
| **MT - Edebi Mod** | Google MADLAD-400 3B INT8 | GPU (NVIDIA CUDA) | **~3.2 GB** | ~200 ms |
| **VAD (Ses Aktivite)** | Silero VAD v5 (ONNX) & RMS | CPU Native | **0 MB** | < 0.5 ms |
| **Ses Yakalama** | PipeWire 48kHz Native / PulseAudio | Ses Sunucusu | **0 MB** | < 5 ms |
| **Arayüz (UI)** | PySide6 Frameless Transparent Overlay | GPU / X11 / Wayland | **~45 MB** | 60 FPS |

---

## ⚡ 1. Tek Tıkla Taşınabilir Kurulum (Önerilen)

1. [Releases](https://github.com/TunahanBasri/GroundEar/releases) sayfasından `GroundEar-v1.4.0-Linux.zip` paketini indirin ve çıkartın.
2. Başlatıcıyı çalıştırın (ilk açılışta izole `.venv` ortamını otomatik hazırlar):
   ```bash
   ./GroundEar.sh
   ```

> 💡 **İpucu:** Arch Linux ve CachyOS sistemlerde PipeWire ve PortAudio varsayılan gelir. Ubuntu/Debian kullanıyorsanız `sudo apt install python3-venv libportaudio2 pulseaudio-utils` paketlerinin kurulu olduğundan emin olun.

---

## 💻 2. Kaynak Koddan Çalıştırma

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Grafiksel Arayüz (PySide6 Şeffaf HUD)
python src/main.py

# Saf Terminal (CLI) Modu
python src/main.py --cli
```

---

## 🔊 3. PipeWire 48kHz & Ses Yakalama Notları

- **Doğal 48kHz Loopback:** Linux sürücüsü (`linux_cascade.py`) aktif PipeWire ve PulseAudio çıkışlarını (`pactl list sinks`) otomatik tarar, sistemin doğal **48.000 Hz** saatinde ses yakalayarak `xrun` cızırtısını önler ve dahili `PolyphaseResampler` ile kayıpsız 16kHz'e dönüştürür.
- **Wayland Desteği:** Wayland masaüstlerinde şeffaf overlay için `QT_QPA_PLATFORM=wayland;xcb` ortam değişkeni otomatik tanımlanır.

---

## 🖥️ 4. Linux Pencere Yöneticileri (X11 & Wayland) ve Tıklama Geçirgenliği

1. **X11 Ortamı:** `Qt.WindowTransparentForInput` ve `XShape` / `XFixes` uzantıları fare tıklamalarının arkadaki pencereye geçmesini doğrudan destekler.
2. **Wayland Ortamı (KWin, Mutter, Hyprland, Sway):** Wayland'ın güvenlik izolasyonu gereği global kısayol ve girdi geçirgenliği kullanılan compositor kurallarına tabidir. Hyprland veya Sway kullanıyorsanız `windowrule = nofocus,^(GroundEar)$` ve `pin` kurallarıyla tam geçirgenlik sağlayabilirsiniz. Oyunları **Borderless Windowed** modunda çalıştırmanız önerilir.

---

## 📜 Lisans

GroundEar, **PolyForm Noncommercial License 1.0.0** ile korunmaktadır — **Kaynağı Görüntülenebilir (Source-Available) Topluluk Sürümü**. Ayrıntılar için [`LICENSE`](../LICENSE) belgesini inceleyin.
