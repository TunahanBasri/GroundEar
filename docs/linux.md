# 🐧 GroundEar :: Linux Setup & Configuration Guide

> **🌐 Languages:** **🇬🇧 English Guide** · [🇹🇷 Türkçe Kılavuz](LINUX_TR.md)
>
> **100% Offline Inference · Edge-Native AI · Zero-Cloud · No Game-Process Injection**  
> Tested Distributions: **Arch Linux / CachyOS**, **Ubuntu 22.04+**, **Fedora**, **Debian**

---

## 🏗️ Linux Pipeline & Hardware Budget

GroundEar decouples speech recognition and neural translation so laptops with entry-level GPUs (4 GB VRAM) run smoothly without dropping game frames or audio buffers:

| Component | Engine | Target Device | VRAM Footprint | Latency |
| :--- | :--- | :--- | :---: | :---: |
| **STT (Speech-to-Text)** | Alibaba SenseVoice / Paraformer | CPU (4–6 P-Cores) | **0 MB** | ~35–115 ms |
| **MT - Fast Mode** | Meta NLLB-200 1.3B INT8 | GPU (NVIDIA CUDA) | **~1.5 GB** | ~60 ms |
| **MT - Literary Mode** | Google MADLAD-400 3B INT8 | GPU (NVIDIA CUDA) | **~3.2 GB** | ~200 ms |
| **VAD (Voice Activity)** | Silero VAD v5 (ONNX) & RMS | CPU Native | **0 MB** | < 0.5 ms |
| **Audio Capture** | Native 48kHz PipeWire / PulseAudio | Audio Server | **0 MB** | < 5 ms |
| **HUD Overlay** | PySide6 Frameless Transparent HUD | GPU / X11 / Wayland | **~45 MB** | 60 FPS |

---

## ⚡ 1. Quickstart: Portable Linux Bundle (Recommended)

1. Download **`GroundEar-v1.4.0-Linux.zip`** from [Releases](https://github.com/TunahanBasri/GroundEar/releases) and extract it anywhere.
2. Launch the automated setup & runner script (creates an isolated `.venv` automatically on first launch):
   ```bash
   ./GroundEar.sh
   ```

> 💡 **System Dependencies:** Arch Linux and CachyOS include PipeWire and PortAudio out of the box. On Ubuntu/Debian, ensure `python3-venv`, PortAudio, and `pactl` utilities are installed:
> ```bash
> sudo apt install python3-venv libportaudio2 pulseaudio-utils
> ```

---

## 💻 2. Running from Source

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Launch GUI (PySide6 Transparent HUD + Control Panel)
python src/main.py

# Launch Headless Terminal (CLI) Mode
python src/main.py --cli
```

---

## 🔊 3. Native 48 kHz PipeWire & Audio Loopback Notes

- **Zero-Glitch 48 kHz Capture:** GroundEar enumerates active output sinks via `pactl list sinks` and captures desktop audio at PipeWire's native **48,000 Hz** clock (avoiding server-side resampling underruns / `xrun`), then downsamples cleanly to 16,000 Hz inside its internal `PolyphaseResampler`.
- **Automatic Display Platform Fallback:** Sets `QT_QPA_PLATFORM=wayland;xcb` automatically for seamless compatibility across Wayland and X11 sessions.

---

## 🖥️ 4. Window Managers (X11 vs. Wayland) & Click-Through Mode

1. **X11 Sessions:** `Qt.WindowTransparentForInput` and `XShape` / `XFixes` extensions natively pass mouse clicks straight through the subtitle HUD into underlying games and applications.
2. **Wayland Compositors (KWin, Mutter, Hyprland, Sway):** Due to Wayland's strict client isolation model, global hotkey capture and input pass-through depend on compositor window rules:
   - On tiling compositors like **Hyprland** or **Sway**, you can add `windowrule = nofocus,^(GroundEar)$` and `pin` rules for persistent click-through behavior.
   - Configure games to run in **Borderless Windowed** mode so the subtitle overlay renders cleanly on top.

---

## 📜 License

GroundEar is licensed under the **PolyForm Noncommercial License 1.0.0** — **Source-Available Community Edition**. Free for personal, educational, and noncommercial use. See [`LICENSE`](../LICENSE) for full terms.
