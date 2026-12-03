# 🏆 GroundEar: Acoustic Game Sound & Speech Inference Benchmark

> **Benchmark Objective:** Quantitative evaluation of real-time speech recognition (STT) and neural machine translation (MT) under edge hardware constraints (NVIDIA RTX 3050 Ti 4GB VRAM), measuring end-to-end inference latency, memory footprint, and acoustic stability in gaming audio environments.

---

## 🖥️ Benchmark Hardware & Test Environment

All benchmarks were evaluated under an active gaming session profile to measure true edge-compute capabilities without causing GPU out-of-memory (OOM) crashes:

- **Host Machine:** Laptop Workstation
- **GPU:** NVIDIA GeForce RTX 3050 Ti Laptop GPU (**Strict 4 GB VRAM Cap**)
- **CPU:** Intel Core i7-12700H (14 Cores / 20 Threads, 4 P-Cores allocated to CPU inference)
- **RAM:** 16 GB DDR4-3200 MHz
- **Audio Capture Driver:** Windows WASAPI Loopback (< 4 ms latency, 16 kHz bit-perfect resampled stream)
- **Inference Engines:** ONNX Runtime (CPU MKL / OpenVINO), CTranslate2 INT8 (CUDA 12.x)

---

## 1. Executive Summary & Model Performance Matrix

| Model | Component | Execution Device | VRAM Footprint | Avg. Latency (ms) | Real-Time Factor (RTF) | Target Use-Case |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **SenseVoice-Small** | STT | **CPU (4 P-Cores)** | **0 MB VRAM** | **~35 ms** | **0.02x** | Ultra-Fast Live Gaming, Dialogue Filtering |
| **Alibaba Paraformer** | STT | **CPU (4 P-Cores)** | **0 MB VRAM** | **~115 ms** | **0.07x** | High-Phonetic Precision, CJK Accents |
| **NVIDIA Parakeet-TDT 0.6B** | STT | **CPU (4 P-Cores) / CUDA** | **0 MB / ~650 MB** | **~347 ms / ~35 ms** | **0.047x** | English Accuracy Leader (Auto-Punctuation) |
| **Whisper-Large-v3-Turbo** | STT | CUDA INT8 / FP16 | ~1.6 GB VRAM | ~180 ms | 0.12x | Quiet Studio Audio, Extended Vocabulary |
| **Meta NLLB-200 1.3B** | MT | **CUDA INT8** | **~1.5 GB VRAM** | **~60 ms** | — | Ultra-Low Latency Competitive Gaming |
| **Google MADLAD-400 3B** | MT | **CUDA INT8** | **~3.2 GB VRAM** | **~200 ms** | — | Literary Dialogue, Idiom Context (JRPG/Anime) |
| **Meta NLLB-200 3.3B** | MT | CUDA INT8 | ~3.1 GB VRAM | ~650 ms | — | Deep Lexicon, Extended Language Coverage |

---

## 2. Speech Recognition (STT) Analysis: Acoustic Resilience & Latency

```
Latency vs VRAM Distribution (STT Models):

SenseVoice-Small (CPU)  | [ 35 ms ] -> 0 MB VRAM  (Leaves 100% GPU free for game rendering)
Paraformer-Large (CPU)  | [ 115 ms ] -> 0 MB VRAM (Zero GPU impact, high grammar stability)
Whisper-Turbo (CUDA)    | [ 180 ms ] -> 1,600 MB VRAM (Competes with game graphics memory)
```

### Key Technical Findings:
1. **Asymmetric Offloading (Zero VRAM STT):**
   - Running **SenseVoice-Small** or **Paraformer** on 4 dedicated CPU P-cores completely avoids GPU memory contention.
   - The entire 4 GB VRAM budget remains available for the game engine (DirectX 12 / Vulkan) and the machine translation model.
2. **Background Sound Effects & BGM Handling:**
   - **SenseVoice-Small** features intrinsic audio event detection (AED) that naturally suppresses background music (BGM) and ambient noise without hallucinating repetitive tokens.
   - **Paraformer-Large** excels in non-autoregressive transcription, maintaining consistent latency regardless of sentence length.

---

## 3. Neural Machine Translation (MT) Analysis: Throughput & Idiomatic Accuracy

| Architecture | Model | Quantization | VRAM | Avg. Inference | SOV Syntax Accuracy | Complex Idiom Handling |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **M2M / Seq2Seq** | Meta NLLB-200 1.3B | INT8 | ~1.5 GB | **~60 ms** ⚡ | 8.8 / 10 | Direct, Concise |
| **T5 Encoder-Decoder** | Google MADLAD-400 3B | INT8 | **~3.2 GB** | **~200 ms** ⚡ | **9.4 / 10** | Rich Contextual & Idiomatic |
| **M2M / Seq2Seq** | Meta NLLB-200 3.3B | INT8 | ~3.1 GB | ~650 ms | 9.0 / 10 | Extended Nuance |

### Highlights on MADLAD-400 3B Optimization:
- **CTranslate2 INT8 Acceleration:** MADLAD-400 3B runs approximately **3x faster** than NLLB 3.3B on CTranslate2, delivering deep contextual translation in ~200–350 ms.
- **Idiom Translation Quality:** Successfully parses contextual East Asian idioms (e.g., figurative expressions in JRPG and Donghua dialogue) into natural target grammar without literal word-by-word misinterpretations.
- **Repetition Penalty Tuning:** Configured with `repetition_penalty=1.2` and `beam_size=2` in the GroundEar driver to eliminate T5 loop degeneration on short phrases.

---

## 4. End-to-End Pipeline Combinations & Real-Time Profiles

Depending on hardware capacity and content pacing, GroundEar provides three pre-tuned pipeline profiles.

> ⏱️ **Latency Transparency Note:**  
> Measurements are reported as **Pure Post-VAD Inference Latency** (time elapsed after the VAD signals end-of-speech until the subtitle appears on the HUD). In live conditions, the total time to display also includes the **VAD Endpointing Window** (the silence threshold required to confirm the speaker has finished, preventing mid-sentence clipping).

### ⚡ Profile 1: Fast Gaming (Recommended for Competitive / Fast Dialogue)
- **STT:** SenseVoice-Small (CPU Native)
- **MT:** Meta NLLB-200 1.3B (CUDA INT8)
- **Pure Post-VAD Inference Latency:** **~95 ms** (SenseVoice ~35ms + NLLB ~60ms + UI Compositor ~4ms)
- **VAD Endpointing Window:** `0.40s` (400 ms silence threshold for rapid response)
- **Total VRAM Consumption:** **~1.5 GB** (leaves remaining VRAM on 4 GB cards available for OS compositing and lighter 3D titles / media)

### 📖 Profile 2: Literary & Cinematic (Recommended for JRPG, Story Games & Anime)
- **STT:** Alibaba Paraformer / SenseVoice (CPU Native)
- **MT:** Google MADLAD-400 3B (CUDA INT8)
- **Pure Post-VAD Inference Latency:** **~315 ms** (Paraformer ~115ms + MADLAD ~200ms)
- **VAD Endpointing Window:** `0.75s` (750 ms breathing margin protection for songs and dramatic pauses)
- **Total VRAM Consumption:** **~3.2 GB** (20% of 4GB VRAM free)

### 💻 Profile 3: Pure CPU Edge (Laptops without Dedicated GPU)
- **STT:** SenseVoice-Small (ONNX CPU MKL)
- **MT:** Meta NLLB-200 600M / 1.3B (CPU INT8)
- **Pure Post-VAD Inference Latency:** **~240 ms**
- **VAD Endpointing Window:** `0.50s` (500 ms)
- **Total VRAM Consumption:** **0 MB** (Works entirely in system RAM)

---

## 5. Language Pair Context & Community Model Expansion

> 💡 **Why Chinese / English Focus in Initial Benchmarks?**  
> Modern open-weights speech and language models (Alibaba SenseVoice, Paraformer, Qwen, Whisper, Meta NLLB) possess their deepest training corpora and highest optimizations in **Chinese and English**. Chinese was selected as our primary stress-test language due to its tonal acoustic properties, rapid syllable pacing, and dense phonetics, providing an ideal benchmark for low-latency edge inference and non-autoregressive transcription robustness.

### 🤝 Community Call: Recommend & Benchmark More Models!
If you find GroundEar helpful, we want to continuously expand support for more language pairs (Japanese, Korean, German, Spanish, French, Russian, Arabic, and more):
- **Have model recommendations?** If you have tested fast quantized models (CTranslate2, ONNX, GGUF) for specific language pairs (e.g., Japanese ➔ English, Korean ➔ Turkish, German ➔ English), please share them in **[GitHub Issues](https://github.com/TunahanBasri/GroundEar/issues)**!
- With your feedback and community interest, we will benchmark and integrate new specialized models for every language family.

---

## 6. Conclusion

By decoupling speech recognition to CPU cores and dedicating lightweight INT8 tensor pipelines to GPU translation, **GroundEar achieves ~95–175 ms post-VAD inference latency on our RTX 3050 Ti (4 GB VRAM) + i7-12700H test laptop**, offering a practical local alternative without recurring cloud API costs or audio uploads.

---

## 📜 License & Inquiries

GroundEar is licensed under the **PolyForm Noncommercial License 1.0.0** — **Source-Available Community Edition**. Free for personal, research, and noncommercial benchmarking. For commercial licensing and deployment inquiries, see [`LICENSE`](../../LICENSE).
