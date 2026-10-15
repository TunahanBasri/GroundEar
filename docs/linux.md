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
| **MT - Edebi Mod** | Google MADLAD-400 3B INT8 | GPU (NVIDIA CUDA) | **~3.5 GB** | ~200 ms |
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
