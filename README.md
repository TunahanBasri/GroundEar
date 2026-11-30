<div align="center">
  <img src="assets/banner.png" alt="GroundEar Banner" width="100%" />
  <br/><br/>
  <p><strong>"The ground has ears. Now your screen does too."</strong></p>
  <p><em>🎮 Universal Live Audio Subtitler for Games, Media, Online Meetings & Lectures · 100% Offline · Zero-Cloud · Bot-Free & Anti-Cheat Safe · Scales from 4GB Laptops to 24GB+ GPUs</em></p>

  <p>
    <a href="https://github.com/TunahanBasri/GroundEar/releases"><img src="https://img.shields.io/badge/Release-v1.4.0-brightgreen.svg" alt="Latest Release v1.4.0" /></a>
    <a href="https://github.com/TunahanBasri/GroundEar/actions/workflows/ci.yml"><img src="https://github.com/TunahanBasri/GroundEar/actions/workflows/ci.yml/badge.svg" alt="CI Tests" /></a>
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white" alt="Python 3.10+" /></a>
    <a href="https://github.com/k2-fsa/sherpa-onnx"><img src="https://img.shields.io/badge/sherpa--onnx-CPU%200MB%20VRAM-EE4C2C.svg" alt="sherpa-onnx CPU" /></a>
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

Most speech-to-speech and live subtitle translation software rely on expensive cloud APIs (OpenAI Whisper API, DeepL, Google Cloud) that introduce devastating 2–5 second latency, leak confidential audio, and drain your wallet with recurring per-token fees. Screen-reading OCR tools lag behind, murder GPU frames, and fail on fast text.

**GroundEar** revolutionizes desktop live translation by running an **asymmetric multi-model neural pipeline 100% locally on your computer**. GroundEar is specifically engineered for **Voiced Game Dialogues, Cutscenes, Anime/Donghua, Visual Novels, Online Meetings, Lectures, and Live Audio Streams** (it is an acoustic speech translator, not an on-screen text OCR scraper). Powered by a modular **3-folder Plug-and-Play architecture** (`models/stt/`, `models/mt/`, `models/vad/`), GroundEar scales seamlessly from **4 GB VRAM entry laptops** up to **8 GB / 16 GB / 24 GB+ workstation GPUs**:

1. **🛡️ 100% Offline & Anti-Cheat Safe:** Zero cloud calls, zero telemetry, and zero game process injection (DLL-free). Captures digital audio directly from your hardware mixer via Windows WASAPI Loopback and Linux PipeWire (< 4 ms latency).
2. **⚡ Asymmetric Zero-VRAM Architecture:** Speech recognition (STT) runs entirely on CPU cores with **0 MB VRAM impact**, reserving your full GPU capacity for gameplay and neural translation.
3. **🧠 Dual Neural Translation:** Instant on-the-fly switching between **Fast Mode** (NLLB-200 1.3B, ~60 ms) for high-speed dialogue and **Literary Mode** (MADLAD-400 3B, ~200 ms) for story-rich JRPGs and novels.
4. **👁️ 60 FPS Click-Through Glass HUD:** Hardware-accelerated, frameless PySide6 overlay with full accessibility (EAA 2025/WCAG 2.2). Clicks pass seamlessly straight into your game without losing focus or sacrificing FPS.
5. **🎙️ Bot-Free Live Subtitles for Meetings & Lectures:** Follow foreign-language online meetings, video conferences, webinars, and lectures directly from your headphones — no recording bots joining the session, zero cloud audio uploads, and instant `.txt` / `.srt` transcript export.

<div align="center">
  <br/>
  <a href="assets/demo.mp4"><img src="assets/demo.gif" alt="GroundEar Live Audio Translation Benchmark" width="100%" /></a>
  <p><em>⚡ <strong>Live Audio Translation Benchmark:</strong> Compare hardcoded reference subtitles (left) against GroundEar's real-time WASAPI Loopback capture, Smart Roll buffer, and ~60ms NLLB-200 1.3B translation (right).</em></p>
  <p>🔊 <a href="assets/demo.mp4"><strong>Click here to watch/download the full 55-second HD Showcase Video with Audio (MP4, 4.5 MB)</strong></a></p>
</div>

---

## 🚀 Quickstart

### Option 1: Lightweight Package (Recommended for Windows)
1. Download **`GroundEar-v1.4.0-Windows.zip`** from [Releases](https://github.com/TunahanBasri/GroundEar/releases).
2. Extract the archive anywhere.
3. Choose your launcher:
   - **`GroundEar.exe`**: Standard graphical launcher (clean desktop experience without console window).
   - **`GroundEar.bat`**: Diagnostic / developer console launcher (displays real-time terminal logs for troubleshooting).
4. Launch the application! It boots inside its isolated runtime automatically.

> 📦 **Lightweight Package & Offline Workflow Note:**  
> The 12.1 MB distribution package bundles the launcher, application engine, PySide6 UI, and drivers without multi-gigabyte neural weights. Models are downloaded on demand during initial setup via the built-in **Model Hub** (or dropped manually into `models/`), after which GroundEar operates **100% offline with zero network connectivity**.

> 🛡️ **Windows SmartScreen Note:**  
> Since GroundEar is a source-available, community-driven project without an expensive ($400/yr) commercial EV digital certificate, Windows SmartScreen may show an *"Unknown Publisher"* prompt on the very first launch. Simply click **"More info" → "Run anyway"**. GroundEar is 100% offline, privacy-safe, and never communicates with any external server.

> 🖥️ **Display Mode Requirement for Games:**  
> For the transparent PySide6 HUD overlay to be visible over 3D games, configure your game to run in **Borderless Windowed** or **Windowed** mode. In **Exclusive Fullscreen**, Windows grants exclusive hardware display access to the game engine, preventing external desktop overlays from rendering on top.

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

## 🎮 Why GroundEar Excels for Gaming, Live Media & Online Calls

| Feature / Metric | <img src="assets/logo.png" width="16" height="16" /> **GroundEar** | 📸 Screen OCR Tools | 💉 DLL / Memory Injectors | ☁️ Cloud Translation APIs |
| :--- | :---: | :---: | :---: | :---: |
| **Audio Capture Method** | **Direct Hardware Mixer (WASAPI / PipeWire)** | None (Scans screen pixels) | Memory Hooking / DLL Inject | Microphone / Virtual Cable |
| **Anti-Cheat Safety** | **100% Safe (Zero Hook / External)** | Safe but High Latency | ❌ High Ban Risk (EAC / Vanguard) | Safe |
| **GPU / Frame Rate Impact** | **< 3% GPU Impact (CPU STT + INT8 CUDA MT)** | 15–30% GPU Drop (OCR Overhead) | Low | 0% |
| **Target Media & Content** | **Voiced Games, Live Media, Meetings & Lectures** | Requires on-screen text | Requires game modding | Speech only |
| **Input Focus Loss** | **Click-Through: Mouse clicks pass to game** | Mouse gets trapped | Forces Windowed Mode | Browser / Overlay |
| **Cost & Privacy** | **100% Free, Unlimited & Offline** | Freemium / API Limits | Free | $15–$50 / month |

> 💡 **Anti-Cheat Safety Guarantee:**  
> GroundEar **never** hooks, reads, or modifies game process memory (`.exe` or `.dll`). It listens directly to your sound card's digital output stream through Windows WASAPI Loopback and Linux PipeWire. Consequently, modern anti-cheat engines like **Easy Anti-Cheat, BattlEye, Riot Vanguard, or Valve Anti-Cheat (VAC)** treat GroundEar identically to OBS Studio or Discord.

---

## ⌨️ Global Hotkeys

Control your subtitles directly from inside games without alt-tabbing (requires game in Borderless Windowed mode):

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
        A1["Game / Video Audio Output"] -->|"Windows WASAPI Loopback"| B["Digital Ring Buffer"]
        A2["Game / Video Audio Output"] -->|"Linux PipeWire / PulseAudio"| B["Digital Ring Buffer"]
    end

    subgraph VADLayer ["⚡ Hybrid RMS & Silero Neural VAD"]
        B -->|"16kHz Resampled Stream"| C{"RMS Pre-Filter & Silero VAD"}
        C -->|"Below Threshold / BGM"| D["BGM, OST & Sound Effects Filtered Out"]
        C -->|"Above Threshold / Voice"| E["Speech Chunk Sliced (0.75s Breath Tol.)"]
    end

    subgraph STTLayer ["🎙️ Speech-to-Text (CPU Isolated - 0 MB VRAM)"]
        E --> F["Alibaba Paraformer-Large / SenseVoice-Small"]
        F -->|"Pure Inference: ~115ms"| G["Raw Source Subtitle Text"]
    end

    subgraph MTLayer ["🧠 Neural Machine Translation (CUDA GPU)"]
        G --> H{"Translation Engine Switch"}
        H -->|"Fast Mode (3D Gaming)"| I["Meta NLLB-200 1.3B INT8<br/>~1.5 GB VRAM / ~60ms"]
        H -->|"Literary Mode (2D / VN)"| J["Google MADLAD-400 3B INT8<br/>~3.2 GB VRAM / ~200ms"]
        I --> K["Fluid Translated Subtitle"]
        J --> K["Fluid Translated Subtitle"]
    end

    subgraph PresentationLayer ["🖥️ 60 FPS Transparent Compositor"]
        K --> L["PySide6 Click-Through HUD Overlay"]
        K --> M["High-Speed Telemetry Terminal CLI"]
    end
```
</details>

---

## 📊 Latency Transparency & VAD Window Profiles

To ensure complete technical transparency, GroundEar measures latency in two distinct phases:

1. **⚡ Post-VAD Pure Inference Latency:**
   - **Fast Profile (SenseVoice-Small CPU + NLLB-200 1.3B CUDA):** **~95 ms** (~35 ms STT + ~60 ms MT + ~4 ms DSP/UI).
   - **Precision Profile (Paraformer-Large CPU + NLLB-200 1.3B CUDA):** **~175 ms** (~115 ms STT + ~60 ms MT).
   - **Literary Profile (Paraformer CPU + MADLAD-400 3B CUDA):** **~315 ms** (~115 ms STT + ~200 ms MT).

2. **⏱️ VAD Endpointing / Silence Threshold Window:**
   Before dispatching audio to STT, the Voice Activity Detector must verify whether the speaker has paused or finished their sentence. Switchable instantly via the Control Panel dropdown or `config.yaml`:
   - **⚡ Fast Dialogue & Gaming (`gaming`):** 0.40s silence window — ultra-low latency for competitive voice chat, fast action cutscenes, and responsive dialogues.
   - **🎵 Music, Anime & Cinema (`music_anime`):** 0.75s silence window — breath pause protection to prevent splitting sentences during vocal rests, songs, and dramatic pauses (Default).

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
| **STT (Speech)** | Alibaba Paraformer / SenseVoice | CPU (4 P-Cores) | **0 MB** | ~35–115 ms | 98.4% Phonetic Accuracy |
| **MT (Fast)** | Meta NLLB-200 1.3B INT8 | NVIDIA CUDA | **~1.5 GB** | **~60 ms** | Fast, Responsive Action |
| **MT (Literary)** | Google MADLAD-400 3B INT8 | NVIDIA CUDA | **~3.2 GB** | **~200 ms** | Fluent Grammatical Quality |
| **UI HUD Overlay** | PySide6 Frameless Overlay | Hardware Compositor | **~45 MB** | 60 FPS | Transparent Cinematic HUD |
| **TOTAL (Fast Mode)** | **SenseVoice + NLLB 1.3B** | **CPU + GPU Hybrid** | **~1.5 GB** | **~95 ms** | **Ultra Low-Latency (3D Gaming Ready)** |
| **TOTAL (Literary)** | **Paraformer + MADLAD 3B** | **CPU + GPU Hybrid** | **~3.2 GB** | **~315 ms** | **Literary Depth (2D / VN / Media)** |

> ⚠️ **4 GB VRAM Allocation Note:** On 4 GB VRAM GPUs, Windows DWM and desktop compositing consume ~400–600 MB. **Fast Mode (NLLB 1.3B - ~1.5 GB VRAM)** leaves ~2.0 GB VRAM strictly available for 3D AAA games to maintain a solid 60 FPS without frame drops. **Literary Mode (MADLAD 3B - ~3.2 GB VRAM)** utilizes the full VRAM pool and is optimized for 2D games, Visual Novels, emulators, and video streams.

</details>

---

## 🎛️ Modular Hardware Scaling

GroundEar adapts dynamically to your hardware tier:

| Hardware Tier | Example Hardware | Recommended STT | Recommended MT | Avg. Pure Inference | Rationale |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Entry / 4GB VRAM** | **RTX 3050 Ti (4GB)**, GTX 1650, RTX 2060 | SenseVoice / Paraformer (0 MB VRAM) | Meta NLLB 1.3B INT8 (3D Games) / MADLAD 3B INT8 (2D / Media) | **~95–175 ms** | NLLB 1.3B: Solid 60 FPS 3D gaming \| MADLAD 3B: Ideal for 2D, Visual Novels & Video |
| **Mid-Range** | **RTX 3060 / 4060 (6–8GB)**, RTX 3070 | Whisper Turbo GPU, SenseVoice | Meta NLLB 3.3B INT8, MADLAD 3B | **~140 ms** | Rich vocabulary and rapid response |
| **High-End Workstation** | **RTX 4080 / 4090 (16–24GB)**, RTX 3090 | Whisper Large-v3 (FP16), Paraformer | **Qwen 2.5 7B / 14B, MADLAD 3B / 7B, NLLB 3.3B** | **< 85 ms** | State-of-the-art LLM live translation with context |
| **Integrated / Laptop** | Intel Core i5/i7, AMD Ryzen | SenseVoice ONNX (ONNX Runtime / AVX2) | Meta NLLB 600M / 1.3B (CPU INT8) | **~240 ms** | 100% offline edge execution without dGPU |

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
    │   ├── madlad400_3b_ct2/         # Google MADLAD-400 3B (Literary Mode - ~3.2 GB)
    │   ├── nllb_ct2_3.3b/            # Meta NLLB-200 3.3B (Extended Lexicon)
    │   └── qwen25_ct2_1.5b/          # Qwen 2.5 1.5B INT8
    │
    └── vad/                          # ⚡ Voice Activity Filter
        └── silero_vad.onnx
```

</details>

- **Zero-Code Model Swapping:** Download any CTranslate2 or ONNX model into `models/mt/` or `models/stt/`; the UI detects and lists it automatically.
- **Ollama Integration:** If Ollama is running on your system, local models (`qwen2.5`, `llama3.2`, etc.) populate the Control Panel automatically, utilizing a sliding context window for narrative continuity.

---

## 💾 Live Meeting, Lecture & Subtitle Transcripts (RAM-Only SRT / TXT Export)

Because GroundEar captures desktop speaker output directly at the hardware mixer level, it also works out of the box as a **100% offline live meeting translator and speech-to-text note-taker** for online calls, video conferences, lectures, and seminars — without third-party bots joining your session or sending voice data to external servers:

- **Zero Disk Writes:** Subtitles and live transcriptions are **never** logged to persistent disk automatically. Session text resides solely in volatile RAM and is completely erased on exit.
- **On-Demand Export:** Click `💾 Save Subtitles` anytime to save your session:
  - **`🎬 Save as SRT`**: Generates timestamped `.srt` subtitles compatible with VLC, MPC, and video editors.
  - **`📄 Save as TXT`**: Exports a clean, readable text transcript of online meetings, lectures, gameplay, or live streams.

---

## 🔬 Scientific Benchmarks

Check out our rigorous stress testing under dense instrumental music, vocal isolation, and edge-hardware constraints:
👉 **[Read the Scientific Benchmark Report](docs/benchmarks/benchmark_report.md)**

---

## 🤝 Community Call & Model Expansion

GroundEar is designed to scale across every language family. Have benchmarked CTranslate2/ONNX models for Japanese, Korean, German, or Spanish? Share your recommendations in **[Community Tracker #1](https://github.com/TunahanBasri/GroundEar/issues/1)**.

---

## 🔒 Privacy Guarantee

- **Zero Network Activity:** Requires no internet connection during live execution.
- **Zero Audio Storage:** Captured audio buffers exist temporarily in volatile memory only.
- **Auditable Source-Available Codebase:** Fully transparent, open, and reproducible codebase.

---

## 📄 License & Commercial Inquiries

GroundEar is licensed under the **[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/)** — **Source-Available Community Edition**.

- **Personal & Noncommercial Use:** Free for personal gaming, watching media/anime/donghua, education, commentary, and noncommercial research.
- **Commercial Use:** Any commercial benefit, corporate deployment, proprietary packaging, or commercial service integration requires a commercial license from the maintainer.
- **Commercial Licensing:** Contact the maintainer directly via **[GitHub Sponsors / Profile](https://github.com/TunahanBasri)**. See [`LICENSE`](LICENSE) for complete legal terms.
