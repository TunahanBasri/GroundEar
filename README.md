<div align="center">
  <img src="assets/banner.png" alt="GroundEar Banner" width="100%" />
  <br/><br/>
  <p><strong>"The ground has ears. Now your screen does too."</strong></p>
  <p><em>Local, real-time desktop audio subtitler and speech translator for voiced games, media, online meetings, and lectures.</em></p>

  <p>
    <a href="https://github.com/TunahanBasri/GroundEar/releases"><img src="https://img.shields.io/badge/Release-v1.4.0-brightgreen.svg" alt="Latest Release v1.4.0" /></a>
    <a href="https://github.com/TunahanBasri/GroundEar/actions/workflows/ci.yml"><img src="https://img.shields.io/badge/CI-Passing-brightgreen.svg" alt="CI Tests" /></a>
    <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white" alt="Python 3.10+" /></a>
    <a href="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20(PipeWire)-lightgrey.svg"><img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20(PipeWire)-lightgrey.svg" alt="Platform" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-PolyForm--Noncommercial--1.0.0-orange.svg" alt="License: PolyForm Noncommercial 1.0.0" /></a>
    <a href="https://github.com/sponsors/TunahanBasri"><img src="https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa.svg?logo=githubsponsors&logoColor=white" alt="Sponsor on GitHub" /></a>
  </p>

  <p>
    <strong>Documentation:</strong>
    <a href="README.md">English</a> ·
    <a href="docs/README_TR.md">Türkçe</a> ·
    <a href="docs/USER_GUIDE_TR.md">Kullanım Kılavuzu</a> ·
    <a href="docs/benchmarks/benchmark_report.md">Benchmarks</a>
  </p>
</div>

---

## Overview

Real-time speech translation usually forces a trade-off between **recurring cloud API fees** (2–5s network latency and audio leaving your machine) or **heavy local pipelines** that exhaust GPU memory on standard laptops. Screen-scraping OCR tools only work when text is already visible on screen.

**GroundEar** is a local, low-VRAM desktop alternative for **voiced game dialogues, cutscenes, anime/donghua, visual novels, online meetings, lectures, and live streams** *(acoustic speech-to-subtitle translation, not screen OCR)*. Using a modular 3-folder architecture (`models/stt/`, `models/mt/`, `models/vad/`), it splits inference across your CPU and GPU:

1. **Local Offline Inference:** Runtime libraries and chosen model weights download once during initial setup; after setup, live audio capture, transcription, and translation run **100% locally offline** with zero cloud calls or telemetry.
2. **No Game-Process Injection:** Captures system output audio through standard OS mixer interfaces — **Windows WASAPI Loopback** and **Linux PipeWire** — without reading game memory or injecting DLLs.
3. **CPU + INT8 GPU Split (Low-VRAM Optimization):** Speech recognition (`sherpa-onnx` INT8) runs on CPU cores with **0 MB GPU VRAM** usage, reserving GPU memory for gameplay and `CTranslate2` INT8 neural translation (**Fast Mode:** NLLB-200 1.3B, ~1.5 GB VRAM | **Literary Mode:** MADLAD-400 3B, ~3.2 GB VRAM).
4. **Click-Through Transparent HUD:** Frameless PySide6 overlay (tested at 60 FPS) with WCAG 2.2 accessibility support, allowing mouse clicks to pass through to underlying windows.
5. **Bot-Free Meeting & Lecture Transcripts:** Transcribe and translate online meetings, webinars, and lectures directly from headphone output without third-party bots joining the call, with optional RAM-only `.txt` / `.srt` export.

<div align="center">
  <br/>
  <a href="assets/demo.mp4"><img src="assets/demo.gif" alt="GroundEar Live Audio Translation Benchmark" width="100%" /></a>
  <p><em><strong>Live Audio Translation Showcase:</strong> Hardcoded reference subtitles (left) compared against GroundEar's real-time WASAPI Loopback capture, Smart Roll buffer, and ~60 ms NLLB-200 1.3B translation (right).</em></p>
  <p><a href="assets/demo.mp4"><strong>Watch / Download the 55-second HD Showcase Video with Audio (MP4, 4.5 MB)</strong></a></p>
</div>

---

## Quickstart

### Option 1: Portable Package (Recommended for Windows)
1. Download **`GroundEar-v1.4.0-Windows.zip`** from [Releases](https://github.com/TunahanBasri/GroundEar/releases).
2. Extract the archive anywhere.
3. Choose your launcher:
   - **`GroundEar.exe`**: Graphical launcher (sets up an isolated `_runtime/` environment on first run without modifying system Python).
   - **`GroundEar.bat`**: Console launcher (displays real-time terminal logs for diagnostics).
4. Open the **Models** tab to download your preferred speech and translation weights once, then press **Start Live Translation**.

> [!NOTE]
> **Package Footprint, SmartScreen & Display Mode**
> - **On-Demand Weights:** The 12.1 MB archive ships without multi-gigabyte model files. Weights are downloaded once via the built-in **Model Hub** (or placed manually under `models/`), after which GroundEar runs completely offline.
> - **Windows SmartScreen:** Because this community build is not signed with a commercial EV code-signing certificate, Windows may display an *"Unknown Publisher"* prompt on first launch (*More info* -> *Run anyway*).
> - **Borderless Windowed Mode:** For the transparent HUD to render above 3D games, set your game display mode to **Borderless Windowed** or **Windowed** rather than *Exclusive Fullscreen*.

### Option 2: Running from Source (Developers)

```bash
git clone https://github.com/TunahanBasri/GroundEar.git
cd GroundEar

python -m venv .venv
.venv\Scripts\activate   # Linux: source .venv/bin/activate

pip install -r requirements.txt
python src/main.py
```

For Linux **PipeWire, ALSA, X11, and Wayland** setup details, see [docs/linux.md](docs/linux.md).

---

## Comparison Across Desktop Translation Approaches

| Feature / Metric | **GroundEar** | Screen OCR Tools | DLL / Memory Injectors | Cloud Translation APIs |
| :--- | :---: | :---: | :---: | :---: |
| **Audio Capture Method** | **OS Audio Loopback (WASAPI / PipeWire)** | None (Scans screen pixels) | Memory Hooking / DLL Inject | Microphone / Virtual Cable |
| **Game Process Interaction** | **No Process Injection / No Memory Access** | External, high GPU load | Modifies game process | External |
| **GPU Overhead** | **CPU STT (0 MB VRAM) + INT8 CUDA MT** | 15–30% GPU load (OCR) | Low | 0% |
| **Target Media & Content** | **Voiced Games, Live Media, Meetings & Lectures** | Requires on-screen text | Requires game modding | Speech only |
| **Input Focus Handling** | **Click-Through HUD (Borderless Windowed)** | Mouse can get trapped | Varies by hook | Browser / Overlay |
| **Cost & Privacy** | **Free Community Edition · Local Offline** | Freemium / API Limits | Free | $15–$50 / month |

> [!IMPORTANT]
> **Game & Anti-Cheat Compatibility:** GroundEar does not inject DLLs, read game memory, or modify game processes; it captures system audio through standard operating-system audio interfaces (`WASAPI Loopback` on Windows and `PipeWire` on Linux). However, compatibility with individual games and third-party anti-cheat systems is **not guaranteed or officially verified**.

---

## Global Hotkeys

Control the overlay without leaving your active window (requires Borderless Windowed mode in games):

| Shortcut | Action | Description |
| :--- | :--- | :--- |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>H</kbd> | **Ghost Mode** | Show or hide the subtitle overlay |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>P</kbd> | **Pause / Resume** | Pause and resume audio capture and translation |
| <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>L</kbd> | **Click-Through Lock** | Toggle mouse click pass-through to underlying windows |

---

## System Architecture

GroundEar decouples audio ingestion, speech recognition, and translation into an asymmetric, hardware-isolated pipeline:

<details>
<summary><b>Expand System Architecture Diagram</b></summary>

```mermaid
flowchart TD
    subgraph AudioCapture ["OS Hardware Loopback (No Process Hook)"]
        A1["Game / Media / Call Output"] -->|"Windows WASAPI Loopback"| B["Digital Ring Buffer"]
        A2["Game / Media / Call Output"] -->|"Linux PipeWire / PulseAudio"| B["Digital Ring Buffer"]
    end

    subgraph VADLayer ["Hybrid RMS & Silero Neural VAD"]
        B -->|"48kHz to 16kHz Polyphase Resampler"| C{"RMS Pre-Filter & Silero VAD v5"}
        C -->|"Below Threshold / BGM"| D["Ambient Noise & Music Filtered"]
        C -->|"Above Threshold / Voice"| E["Speech Segment (0.75s Breath Margin)"]
    end

    subgraph STTLayer ["Speech-to-Text (CPU Isolated - 0 MB VRAM)"]
        E --> F["Alibaba Paraformer-Large / SenseVoice-Small"]
        F -->|"Pure Inference: ~35-115ms"| G["Source Transcript"]
    end

    subgraph MTLayer ["Neural Machine Translation (CUDA GPU)"]
        G --> H{"Translation Engine"}
        H -->|"Fast Mode"| I["Meta NLLB-200 1.3B INT8<br/>~1.5 GB VRAM / ~60ms"]
        H -->|"Literary Mode"| J["Google MADLAD-400 3B INT8<br/>~3.2 GB VRAM / ~200ms"]
        I --> K["Translated Subtitle"]
        J --> K["Translated Subtitle"]
    end

    subgraph PresentationLayer ["Transparent Desktop Compositor"]
        K --> L["PySide6 Click-Through HUD"]
        K --> M["Headless CLI Output"]
    end
```
</details>

---

## Latency & VAD Endpointing Profiles

GroundEar reports latency across two distinct stages:

1. **Post-VAD Pure Inference Latency:**
   - **Fast Profile (SenseVoice-Small CPU + NLLB-200 1.3B CUDA):** **~95 ms** (~35 ms STT + ~60 ms MT + ~4 ms DSP/UI).
   - **Precision Profile (Paraformer-Large CPU + NLLB-200 1.3B CUDA):** **~175 ms** (~115 ms STT + ~60 ms MT).
   - **Literary Profile (Paraformer CPU + MADLAD-400 3B CUDA):** **~315 ms** (~115 ms STT + ~200 ms MT).

2. **VAD Endpointing / Silence Threshold Window:**
   Before dispatching audio to STT, the Voice Activity Detector waits for a configurable pause to confirm end-of-utterance (switchable live in the Control Panel or `config.yaml`):
   - **Fast Dialogue & Gaming (`gaming`):** `0.40s` silence window for rapid turn-taking and action cutscenes.
   - **Music, Anime & Cinema (`music_anime`):** `0.75s` silence window (default) to avoid splitting sentences across brief vocal breaths.

---

## Hardware Budget & Performance Matrix

<details>
<summary><b>Expand 4 GB VRAM Edge Hardware Budget & Latency Breakdown</b></summary>
<br/>

Validated Test Environment: **Intel Core i7-12700H (14 Cores) + NVIDIA RTX 3050 Ti Laptop (4 GB VRAM) + 16 GB DDR4-3200 MHz RAM**

| Component | Engine / Model | Hardware Target | VRAM Usage | Pure Inference Latency (Post-VAD) | Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Audio Capture** | WASAPI / PipeWire | OS Audio Driver | **0 MB** | < 4 ms | 48kHz -> 16kHz resampled loopback |
| **VAD Filter** | Hybrid RMS + Silero VAD v5 (ONNX) | CPU Native | **0 MB** | ~0.2 ms | Neural voice / BGM separation |
| **STT (Speech)** | Alibaba Paraformer / SenseVoice (INT8) | CPU (4 P-Cores) | **0 MB** | ~35–115 ms | 3.75%–6.78% CER on CJK dialogue test |
| **MT (Fast)** | Meta NLLB-200 1.3B INT8 (`CTranslate2`) | NVIDIA CUDA | **~1.5 GB** | **~60 ms** | Low-latency dialogue translation |
| **MT (Literary)** | Google MADLAD-400 3B INT8 (`CTranslate2`) | NVIDIA CUDA | **~3.2 GB** | **~200 ms** | Contextual phrasing |
| **UI HUD Overlay** | PySide6 Frameless Overlay | Desktop Compositor | **~45 MB** | Tested at 60 FPS | Click-through transparent HUD |
| **TOTAL (Fast Mode)** | **SenseVoice + NLLB 1.3B** | **CPU + GPU Hybrid** | **~1.5 GB** | **~95 ms** | **Low-VRAM Profile (Tested on 4GB GPU)** |
| **TOTAL (Literary)** | **Paraformer + MADLAD 3B** | **CPU + GPU Hybrid** | **~3.2 GB** | **~315 ms** | **Literary Profile (2D / VN / Media)** |

> [!NOTE]
> **4 GB VRAM Practical Considerations:** On 4 GB GPUs, the OS desktop compositor typically reserves ~400–600 MB VRAM. **Fast Mode (~1.5 GB VRAM)** leaves roughly ~1.8–2.0 GB available for lighter 3D titles, older/indie games, and desktop media; VRAM-heavy modern AAA games may require lowering in-game texture settings or using CPU translation. **Literary Mode (~3.2 GB VRAM)** occupies most of a 4 GB card and is intended for 2D games, visual novels, videos, and meetings.

</details>

---

## Hardware Scaling (Validated Baseline & Reference Tiers)

Empirically tested on **Intel Core i7-12700H + RTX 3050 Ti Laptop (4 GB VRAM)**; other tiers below are architectural reference estimates based on quantized model footprints:

| Hardware Tier | Status / Example Hardware | Recommended STT | Recommended MT | Typical Post-VAD Inference | Notes |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Entry / 4GB VRAM** | **Tested: RTX 3050 Ti (4GB)** *(GTX 1650, RTX 2060)* | SenseVoice / Paraformer (0 MB VRAM) | NLLB 1.3B INT8 (Fast) / MADLAD 3B INT8 (2D & Media) | **~95–175 ms** | Measured on i7-12700H + 4GB Laptop GPU |
| **Mid-Range** | *Estimated:* RTX 3060 / 4060 (6–8GB) | SenseVoice (CPU) / Whisper Turbo | NLLB 3.3B INT8, MADLAD 3B INT8 | *Est. ~120–160 ms* | Additional VRAM headroom for 3D games |
| **Workstation** | *Estimated:* RTX 4080 / 4090 (16–24GB) | Whisper Large-v3, Paraformer | Local Ollama Models (`qwen2.5`), MADLAD 3B | *Est. < 100 ms* | Supports sliding-window local model context |
| **CPU-Only Laptop** | *Estimated:* Modern x86-64 (AVX2) | SenseVoice ONNX (CPU INT8) | NLLB 600M / 1.3B (CPU INT8) | *Est. ~240–400 ms* | Runs entirely in system RAM without dGPU |

---

## Plug-and-Play Model Directory Layout

Models are organized into three self-contained folders under `models/`:

<details>
<summary><b>Expand Default Model Directory Layout (models/stt, models/mt, models/vad)</b></summary>
<br/>

```text
GroundEar/
└── models/
    ├── stt/                          # Speech-to-Text Models
    │   ├── paraformer/               # Alibaba Paraformer-Large (0 MB VRAM)
    │   ├── sensevoice/               # Alibaba SenseVoice-Small (~35ms)
    │   └── whisper-large-v3-turbo/   # OpenAI Whisper Large-v3-Turbo
    │
    ├── mt/                           # Machine Translation Models
    │   ├── nllb_ct2_1.3b/            # Meta NLLB-200 1.3B (Fast Mode)
    │   ├── madlad400_3b_ct2/         # Google MADLAD-400 3B (Literary Mode - ~3.2 GB)
    │   ├── nllb_ct2_3.3b/            # Meta NLLB-200 3.3B
    │   └── qwen25_ct2_1.5b/          # Qwen 2.5 1.5B INT8
    │
    └── vad/                          # Voice Activity Detection
        └── silero_vad.onnx
```

</details>

- **Zero-Code Model Swapping:** Place any compatible `CTranslate2` or `ONNX` model folder into `models/mt/` or `models/stt/`; the Control Panel detects and lists it automatically.
- **Local Ollama Integration:** When Ollama is running locally, installed models (`qwen2.5`, `llama3.2`, etc.) appear in the Control Panel and use a sliding context window for multi-sentence continuity.

---

## Live Meeting, Lecture & Subtitle Transcripts (RAM-Only Export)

Because GroundEar captures desktop speaker output at the OS audio mixer level, it also functions as an **offline live meeting translator and speech-to-text note-taker** for online calls, video conferences, lectures, and seminars — without third-party recording bots joining the session or uploading audio to external servers:

- **Zero Automatic Disk Writes:** Live transcriptions reside solely in volatile RAM during the session and are cleared on exit.
- **On-Demand Export (`Save Subtitles`):**
  - **Save as SRT (`.srt`):** Timestamped subtitle files compatible with standard media players and editors.
  - **Save as TXT (`.txt`):** Clean plain-text transcripts of online meetings, lectures, gameplay, or streams.

---

## Benchmarks & Community

- **Stress Tests & Latency Methodology:** See the [Benchmark Report](docs/benchmarks/benchmark_report.md) for detailed CJK tonal dialogue, background soundtrack isolation, and 4 GB VRAM measurements.
- **Model Recommendations:** Tested a fast quantized `CTranslate2` or `ONNX` model for Japanese, Korean, German, Spanish, or other language pairs? Share your results in [Issue #1](https://github.com/TunahanBasri/GroundEar/issues/1).

---

## Privacy Architecture

- **Zero Runtime Network Traffic:** Requires no internet connection once runtime packages and models are installed.
- **Volatile Audio Buffers:** Captured audio frames exist only in in-memory ring buffers during inference.
- **Auditable Source Code:** Full Python, ONNX, and UI source code is available in this repository for inspection.

---

## License & Commercial Inquiries

GroundEar is licensed under the **[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/)** — **Source-Available Community Edition**.

- **Personal & Noncommercial Use:** Free for personal gaming, watching media, education, commentary, and noncommercial research.
- **Commercial Use:** Commercial deployment, proprietary redistribution, or commercial service integration requires a separate commercial license from the maintainer via [GitHub Profile / Sponsors](https://github.com/TunahanBasri). See [`LICENSE`](LICENSE) for full legal terms.
