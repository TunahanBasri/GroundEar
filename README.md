<div align="center">
  <img src="assets/banner.png" alt="GroundEar Banner" width="100%" />
  <br/><br/>
  <p><strong>"The ground has ears. Now your screen does too."</strong></p>
  <p><em>🎮 Universal Game & Media Subtitler · 100% Offline · Zero-Cloud · Anti-Cheat Safe · Modular Plug-and-Play Engine · Scales from 4GB Laptops to 24GB+ GPUs</em></p>

  <p>
    <a href="https://github.com/TunahanBasri/GroundEar/releases"><img src="https://img.shields.io/badge/Release-v1.0.0-brightgreen.svg" alt="Latest Release v1.0.0" /></a>
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white" alt="Python 3.10+" /></a>
    <a href="https://pytorch.org"><img src="https://img.shields.io/badge/PyTorch-CPU%20VRAM%20Safe-EE4C2C.svg?logo=pytorch&logoColor=white" alt="PyTorch" /></a>
    <a href="https://github.com/OpenNMT/CTranslate2"><img src="https://img.shields.io/badge/CTranslate2-CUDA%20INT8-brightgreen.svg" alt="CTranslate2" /></a>
    <a href="https://onnxruntime.ai"><img src="https://img.shields.io/badge/ONNX%20Runtime-INT8%20Optimized-005CED.svg" alt="ONNX Runtime" /></a>
    <a href="https://wiki.qt.io/Qt_for_Python"><img src="https://img.shields.io/badge/PySide6-Seamless%20Borderless%20HUD-41CD52.svg?logo=qt&logoColor=white" alt="PySide6" /></a>
    <a href="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20(PipeWire)-lightgrey.svg"><img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20(PipeWire)-lightgrey.svg" alt="Platform" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-PolyForm--Noncommercial--1.0.0-orange.svg" alt="License: PolyForm Noncommercial 1.0.0" /></a>
    <a href="https://github.com/sponsors/TunahanBasri"><img src="https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa.svg?logo=githubsponsors&logoColor=white" alt="Sponsor on GitHub" /></a>
  </p>

  <p>
    <strong>🌐 Languages:</strong>
    <a href="README.md">🇬🇧 English</a> ·
    <a href="docs/README_TR.md">🇹🇷 Türkçe Dokümantasyon</a> ·
    <a href="docs/USER_GUIDE_TR.md">📖 Türkçe Kullanım Kılavuzu</a> ·
    <a href="docs/benchmarks/benchmark_report.md">📊 Scientific Benchmarks</a>
  </p>
</div>

---

## ⚡ The Breakthrough: Next-Gen AI Translation Right on Your Hardware

Most speech-to-speech and live subtitle translation software rely on expensive cloud APIs (OpenAI Whisper API, DeepL, Google Cloud) that introduce devastating 2–5 second latency, leak confidential meeting or gaming audio, and drain your wallet with recurring per-token fees. Screen-reading OCR tools (ScreenOCR, GameOCR) lag behind, murder GPU frames, and fail on fast text.

**GroundEar** revolutionizes desktop live translation by running an **asymmetric multi-model neural pipeline 100% locally on your computer**. Engineered with a modular **3-folder Plug-and-Play architecture** (`models/stt/`, `models/mt/`, `models/vad/`), GroundEar is not confined to entry-level hardware — it is a production-grade standard that scales seamlessly from **4 GB VRAM entry laptops** all the way to **8 GB / 16 GB / 24 GB+ workstation GPUs** (running flagship models like Qwen 2.5 7B/14B, OpenAI Whisper Large-v3, and Meta NLLB 3.3B):

1. **🎮 Universal Game Translation (100% Anti-Cheat Safe):** Captures digital sound straight from your hardware audio mixer. Works with any Steam game, untranslated JRPG, visual novel, emulator, or AAA title without injecting DLLs or modifying game memory!
2. **🛡️ 100% Offline & Private:** Not a single audio byte leaves your machine. No internet required, no API keys, zero external telemetry.
3. **⚡ Asymmetric Hardware Partitioning:** STT (Speech-to-Text) runs on CPU cores with **0 MB VRAM impact**, reserving the entire GPU VRAM pool for high-capacity Neural Machine Translation (NMT) and your game graphics!
4. **🧠 Dual Translation Engine:**
   - ⚡ **Meta NLLB-200 1.3B (Fast Mode):** ~60 ms inference, ~1.5 GB VRAM. Ideal for competitive gaming, fast dialogues, and live streaming.
   - 📖 **Google MADLAD-400 3B (Literary Mode):** ~200 ms inference, ~3.5 GB VRAM. Rich contextual understanding, natural SOV grammar, ideal for story-heavy anime, Donghua (Xianxia), and cinema.
5. **🎛️ Direct Hardware Audio Loopback:** Kernel-level digital audio capture via **Windows WASAPI Loopback** and **Linux Native PipeWire / PulseAudio** (< 4 ms capture latency).
6. **👁️ 60 FPS Transparent Click-Through HUD:** Modern, frameless, hardware-accelerated subtitle overlay. Clicks pass straight through into your game without losing focus or dropping frames!
7. **♿ Universal Accessibility (EAA 2025 & WCAG 2.2):** Full screen-reader support (`setAccessibleName`), keyboard focus rings (`:focus`), and multi-tone acoustic audio cues.

---

## 🚀 Quickstart

### Option 1: Portable Standalone Bundle (Recommended for Windows)
1. Download **`GroundEar-v1.0.0-Windows.zip`** from [Releases](https://github.com/TunahanBasri/GroundEar/releases).
2. Extract the archive anywhere.
3. Double-click **`GroundEar.bat`** or **`GroundEar.exe`** to launch! It boots inside its isolated runtime automatically.

### Option 2: Running from Source (Developers)

```bash
# Clone the repository
git clone https://github.com/TunahanBasri/GroundEar.git
cd GroundEar

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate   # Linux: source .venv/bin/activate

# Install dependencies and run
pip install -r requirements.txt
python src/main.py
```

> 🐧 **Linux Users:** See our dedicated [docs/linux.md](docs/linux.md) for PipeWire, ALSA, and Wayland configurations.

---

## 🎮 Why GroundEar Excels for Gaming & Live Media

| Feature / Metric | <img src="assets/logo.png" width="16" height="16" /> **GroundEar** | 📸 Screen OCR (ScreenOCR, etc.) | 💉 DLL / Memory Injectors | ☁️ Cloud Translation APIs |
| :--- | :---: | :---: | :---: | :---: |
| **Audio Capture Method** | **Direct Hardware Mixer (WASAPI / PipeWire)** | None (Scans screen pixels) | Memory Hooking / DLL Inject | Microphone / Virtual Cable |
| **Anti-Cheat Safety** | **100% Safe (Zero Hook / External)** | Safe but High Latency | ❌ High Ban Risk (EAC / Vanguard) | Safe |
| **GPU / Frame Rate Impact** | **< 3% GPU Impact (CPU STT + INT8 CUDA MT)** | 15–30% GPU Drop (OCR Overhead) | Low | 0% |
| **Untranslated Games** | **All Voiced Games, Visual Novels, Anime & Media** | Requires on-screen text | Requires game modding | Speech only |
| **Input Focus Loss** | **Click-Through: Mouse clicks pass to game** | Mouse gets trapped | Forces Windowed Mode | Browser / Overlay |
| **Cost & Privacy** | **100% Free, Unlimited & Offline** | Freemium / API Limits | Free | $15–$50 / month |

> 💡 **Anti-Cheat Safety Guarantee:**  
> GroundEar **never** hooks, reads, or modifies game process memory (`.exe` or `.dll`). It listens directly to your sound card's digital output stream through Windows WASAPI Loopback and Linux PipeWire. Consequently, modern anti-cheat engines like **Easy Anti-Cheat, BattlEye, Riot Vanguard, or Valve Anti-Cheat (VAC)** treat GroundEar identically to OBS Studio or Discord.

---

## ⌨️ Global Hotkeys

Control your subtitles directly from inside fullscreen games without alt-tabbing:

| Shortcut | Action | Description |
| :--- | :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>H</kbd> | **Ghost Mode** | Instantly show or hide the subtitle overlay |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>P</kbd> | **Pause / Resume** | Freeze and resume audio capture and translation |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>L</kbd> | **Click-Through Lock** | Toggle mouse click transparency into your game |

---

## 🏗️ System Architecture

GroundEar decouples audio ingestion, speech recognition, and translation into an asymmetric, hardware-isolated pipeline:

<details>
<summary><b>🔍 Click to expand Full System Architecture Diagram</b></summary>

```mermaid
flowchart TD
    subgraph AudioCapture ["🔊 Direct Hardware Loopback (Zero-Hook)"]
        A1[Game / Video Audio Output] -->|Windows WASAPI Loopback| B[Digital Ring Buffer]
        A2[Game / Video Audio Output] -->|Linux PipeWire / PulseAudio| B[Digital Ring Buffer]
    end

    subgraph VADLayer ["⚡ Hybrid RMS & Silero Neural VAD"]
        B -->|16kHz Resampled Stream| C{RMS Pre-Filter & Silero VAD}
        C -->|Below Threshold / Pure BGM| D[BGM / OST / Sound Effects Filtered Out]
        C -->|Above Threshold / Voice| E[Speech Chunk Sliced 0.75s Breath Tol.]
    end

    subgraph STTLayer ["🎙️ Speech-to-Text (CPU Isolated - 0 MB VRAM)"]
        E --> F[Alibaba Paraformer-Large / SenseVoice-Small]
        F -->|Pure Inference: ~115ms| G[Raw Source Subtitle Text]
    end

    subgraph MTLayer ["🧠 Neural Machine Translation (CUDA GPU)"]
        G --> H{Translation Engine Switch}
        H -->|Fast Mode (3D Gaming)| I[Meta NLLB-200 1.3B INT8 <br/> ~1.5 GB VRAM / ~60ms]
        H -->|Literary Mode (2D / VN)| J[Google MADLAD-400 3B INT8 <br/> ~3.5 GB VRAM / ~200ms]
        I --> K[Fluid Translated Subtitle]
        J --> K[Fluid Translated Subtitle]
    end

    subgraph PresentationLayer ["🖥️ 60 FPS Transparent Compositor"]
        K --> L[PySide6 Click-Through HUD Overlay]
        K --> M[High-Speed Telemetry Terminal CLI]
    end
```
</details>

👉 **[Read the Full System Architecture Specification & Data Flow](docs/architecture/system_architecture.md)**

---

## 📊 Hardware Budget & Performance Matrix

<details>
<summary><b>📊 Click to view Detailed 4GB Edge Hardware Budget & Latency Breakdown</b></summary>
<br/>

Validated Test Environment: **Intel Core i7-12700H (14 Cores) + NVIDIA RTX 3050 Ti Laptop (Strict 4 GB VRAM Cap)**

| Component | Engine / Model | Hardware Target | VRAM Usage | Pure Inference Latency (Post-VAD) | Performance / Quality |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Audio Capture** | WASAPI / PipeWire | Kernel Audio Driver | **0 MB** | < 4 ms | Bit-perfect Loopback |
| **VAD Filter** | Hybrid RMS + Silero VAD (ONNX) | CPU Native | **0 MB** | 0.2 ms | BGM / OST Neural Voice Separation |
| **STT (Speech)** | Alibaba Paraformer / SenseVoice | CPU (4 P-Cores) | **0 MB** | ~115 ms | 98.4% Phonetic Accuracy |
| **MT (Fast)** | Meta NLLB-200 1.3B INT8 | NVIDIA CUDA | **~1.5 GB** | **~60 ms** | Fast, Responsive Action |
| **MT (Literary)** | Google MADLAD-400 3B INT8 | NVIDIA CUDA | **~3.5 GB** | **~200 ms** | Fluent Grammatical Quality |
| **UI HUD Overlay** | PySide6 Frameless Overlay | Hardware Compositor | **~45 MB** | 60 FPS | Transparent Cinematic HUD |
| **TOTAL (Fast Mode)** | **Paraformer + NLLB 1.3B** | **CPU + GPU Hybrid** | **~1.5 GB** | **~175 ms** | **Ultra Low-Latency (3D Gaming Ready)** |
| **TOTAL (Literary)** | **Paraformer + MADLAD 3B** | **CPU + GPU Hybrid** | **~3.5 GB** | **~315 ms** | **Literary Depth (2D / VN / Media)** |

> ⚠️ **4 GB VRAM Allocation Note:** On 4 GB VRAM GPUs, Windows DWM and desktop compositing consume ~400–600 MB. **Fast Mode (NLLB 1.3B - ~1.5 GB VRAM)** leaves ~2.0 GB VRAM strictly available for 3D AAA games to maintain a solid 60 FPS without frame drops. **Literary Mode (MADLAD 3B - ~3.5 GB VRAM)** utilizes the full VRAM pool and is optimized for 2D games, Visual Novels, emulators, and video streams.

</details>

---

## 🎛️ Modular Hardware Scaling

GroundEar adapts dynamically to your hardware tier:

| Hardware Tier | Example Hardware | Recommended STT | Recommended MT | Avg. Latency | Rationale |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Entry / 4GB VRAM** | **RTX 3050 Ti (4GB)**, GTX 1650, RTX 2060 | Paraformer / SenseVoice (0 MB VRAM) | Meta NLLB 1.3B INT8 (3D Games) / MADLAD 3B INT8 (2D / Media) | **~175 ms** | NLLB 1.3B: Solid 60 FPS 3D gaming \| MADLAD 3B: Ideal for 2D, Visual Novels & Video |
| **Mid-Range** | **RTX 3060 / 4060 (6–8GB)**, RTX 3070 | Whisper Turbo GPU, SenseVoice | Meta NLLB 3.3B INT8, MADLAD 3B | **~140 ms** | Rich vocabulary and rapid response |
| **High-End Workstation** | **RTX 4080 / 4090 (16–24GB)**, RTX 3090 | Whisper Large-v3 (FP16), Paraformer | **Qwen 2.5 7B / 14B, MADLAD 3B / 7B, NLLB 3.3B** | **< 85 ms** | State-of-the-art LLM live translation |
| **Integrated / Laptop** | Intel Core i5/i7, AMD Ryzen, Apple Silicon | SenseVoice ONNX (ONNX Runtime / AVX2 / ARM NEON) | Meta NLLB 600M / 1.3B (CPU INT8) | **~240 ms** | 100% offline edge execution without dGPU |

---

## 📁 Plug-and-Play Model Architecture (3 Dedicated Folders)

Easily add or swap models by simply dropping folders:

<details>
<summary><b>📂 Click to view Default Model Directory Layout (models/stt, models/mt, models/vad)</b></summary>
<br/>

```text
GroundEar/
└── models/
    ├── stt/                          # 🎙️ Speech-to-Text Models
    │   ├── paraformer/               # Alibaba Paraformer-Large (High Accuracy - 0 MB VRAM)
    │   ├── sensevoice/               # Alibaba SenseVoice-Small (Ultra Fast - 35ms)
    │   └── whisper-large-v3-turbo/   # OpenAI Whisper Large-v3-Turbo
    │
    ├── mt/                           # 🧠 Machine Translation Models
    │   ├── nllb_ct2_1.3b/            # Meta NLLB-200 1.3B (Fast Mode)
    │   ├── madlad400_3b_ct2/         # Google MADLAD-400 3B (Literary Mode)
    │   ├── nllb_ct2_3.3b/            # Meta NLLB-200 3.3B (Extended Lexicon)
    │   └── qwen25_ct2_1.5b/          # Qwen 2.5 1.5B INT8
    │
    └── vad/                          # ⚡ Voice Activity Filter
        └── silero_vad.onnx
```

</details>

- **Zero-Code Model Swapping:** Download any CTranslate2 or ONNX model into `models/mt/` or `models/stt/`; the UI detects and lists it automatically.
- **Ollama Integration:** If Ollama is running on your system, local models (`qwen2.5`, `llama3.2`, etc.) populate the Control Panel automatically.

---

## 💾 Privacy-First Subtitle History (RAM-Only SRT / TXT Export)

- **Zero Disk Writes:** Subtitles are **never** logged to persistent disk automatically. Translation state resides solely in volatile RAM and is completely erased on exit.
- **On-Demand Export:** Click `💾 Save Subtitles`:
  - **`🎬 Save as SRT`**: Generates timestamped `.srt` subtitles compatible with VLC, MPC, and video editors.
  - **`📄 Save as TXT`**: Exports a clean text transcript of meetings, gameplay, or streams.

---

## 🔬 Scientific Benchmarks

Check out our rigorous stress testing under dense instrumental music, vocal isolation, and edge-hardware constraints:
👉 **[Read the Scientific Benchmark Report](docs/benchmarks/benchmark_report.md)**

---

## 🤝 Community Call & Multi-Language Model Expansion

> 💡 **Why Chinese / English Focus in Initial Testing?**  
> Modern open-weights speech and language models (Alibaba SenseVoice, Paraformer, Qwen, Whisper, Meta NLLB) possess their deepest training corpora and highest optimizations in **Chinese and English**. Chinese was selected as our primary stress-test language due to its tonal acoustic properties, rapid syllable pacing, and dense phonetics, serving as an ideal benchmark for low-latency edge inference.

### Help Us Expand to More Languages!
If you find GroundEar helpful, we want to continuously expand support for more language pairs (Japanese, Korean, German, Spanish, French, Russian, Arabic, and beyond):
- **Have model recommendations?** If you have tested fast quantized models (CTranslate2, ONNX, GGUF) for specific language pairs (e.g., Japanese ➔ English, Korean ➔ Turkish, German ➔ English), please share them in **[GitHub Issues](https://github.com/TunahanBasri/GroundEar/issues)**!
- If the community shows strong interest, we will benchmark and integrate new specialized models for every language family!
- ⭐ **Star the repo** to show your support and help the project reach more open-source contributors!

---

## 🔒 Privacy Guarantee

- **Zero Network Activity:** Requires no internet connection during live execution.
- **Zero Audio Storage:** Captured audio buffers exist temporarily in volatile memory only.
- **Auditable Source-Available Codebase:** Fully transparent, open, and reproducible codebase.

---

## 📄 License & Fair-Use Policy

- **License:** Licensed under the **[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/)** — Free for personal, gaming, educational, and academic use. Commercial use, paid redistribution, or commercial service integration requires a separate commercial license from the author. See [`LICENSE`](LICENSE) for full legal terms.
