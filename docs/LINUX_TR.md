# GroundEar :: Linux Kurulum ve Çalıştırma Kılavuzu

> **Diller:** [English Guide](linux.md) · **Türkçe Kılavuz**
>
> **Yerel Çevrimdışı Çıkarım · Sıfır Bulut · Oyun Sürecine Müdahalesiz**  
> Test Edilen Dağıtımlar: **Arch Linux / CachyOS**, **Ubuntu 22.04+**, **Fedora**, **Debian**

---

## Linux Boru Hattı ve Donanım Bütçesi

GroundEar konuşma tanıma ve nöral çeviriyi birbirinden ayırarak 4 GB VRAM sınırı altındaki dizüstü GPU'larda ekran kartı belleğini ve ses tamponlarını zorlamadan çalışır:

| Bileşen | Kullanılan Motor | Donanım Dağılımı | VRAM Kullanımı | Gecikme |
| :--- | :--- | :--- | :---: | :---: |
| **STT (Ses Tanıma)** | Alibaba SenseVoice / Paraformer | CPU (4–6 P-Core) | **0 MB** | ~35–115 ms |
| **MT - Hızlı Mod** | Meta NLLB-200 1.3B INT8 | GPU (NVIDIA CUDA) | **~1.5 GB** | ~60 ms |
| **MT - Edebi Mod** | Google MADLAD-400 3B INT8 | GPU (NVIDIA CUDA) | **~3.2 GB** | ~200 ms |
| **VAD (Ses Aktivite)** | Silero VAD v5 (ONNX) ve RMS | CPU Native | **0 MB** | < 0.5 ms |
| **Ses Yakalama** | PipeWire 48kHz Native / PulseAudio | Ses Sunucusu | **0 MB** | < 5 ms |
| **Arayüz (UI)** | PySide6 Frameless Transparent HUD | GPU / X11 / Wayland | **~45 MB** | 60 FPS'te test edildi |

---

## 1. Taşınabilir Kurulum (Önerilen)

1. [Releases](https://github.com/TunahanBasri/GroundEar/releases) sayfasından `GroundEar-v1.4.0-Linux.zip` paketini indirin ve çıkartın.
2. Başlatıcıyı çalıştırın (ilk açılışta izole `.venv` ortamını otomatik kurar):
   ```bash
   ./GroundEar.sh
   ```

> [!NOTE]
> **Sistem Paketleri:** Arch Linux ve CachyOS sistemlerde PipeWire ve PortAudio varsayılan gelir. Ubuntu/Debian kullanıyorsanız önce şu paketlerin kurulu olduğundan emin olun:
> ```bash
> sudo apt install python3-venv libportaudio2 pulseaudio-utils
> ```

---

## 2. Kaynak Koddan Çalıştırma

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

## 3. PipeWire 48 kHz ve Ses Yakalama Notları

- **Doğal 48 kHz Yakalama:** Linux sürücüsü (`linux_cascade.py`) aktif ses çıkışlarını (`pactl list sinks`) tarar, sistemin doğal **48.000 Hz** saatinde ses yakalayarak `xrun` cızırtısını önler ve dahili `PolyphaseResampler` ile 16.000 Hz'e indirger.
- **Wayland / X11 Geçişi:** `QT_QPA_PLATFORM=wayland;xcb` ortam değişkeni otomatik tanımlanır.

---

## 4. Pencere Yöneticileri (X11 ve Wayland) & Tıklama Geçirgenliği

1. **X11 Ortamı:** `Qt.WindowTransparentForInput` ve `XShape` / `XFixes` uzantıları fare tıklamalarının arkadaki pencereye geçmesini doğrudan destekler.
2. **Wayland Ortamı (KWin, Mutter, Hyprland, Sway):** Wayland güvenlik izolasyonu gereği global kısayol ve girdi geçirgenliği compositor kurallarına tabidir. Hyprland veya Sway üzerinde `windowrule = nofocus,^(GroundEar)$` ve `pin` kuralları tanımlanabilir. Oyunların **Borderless Windowed** modunda çalıştırılması önerilir.

---

## Lisans

GroundEar, **PolyForm Noncommercial License 1.0.0** ile korunmaktadır ([`LICENSE`](../LICENSE)).
