# GroundEar: Acoustic Audio & Speech Inference Benchmark

> **Benchmark Objective:** Quantitative evaluation of real-time speech recognition (STT) and neural machine translation (MT) under consumer hardware constraints (NVIDIA RTX 3050 Ti 4 GB VRAM), measuring post-VAD inference latency, memory footprint, and acoustic stability under background music.

---

## Benchmark Hardware & Test Environment

All measurements below were recorded on the following baseline system:

- **Host Machine:** Laptop Workstation
- **GPU:** NVIDIA GeForce RTX 3050 Ti Laptop GPU (**4 GB VRAM Cap**)
- **CPU:** Intel Core i7-12700H (14 Cores / 20 Threads, 4 P-Cores allocated to CPU inference)
- **RAM:** 16 GB DDR4-3200 MHz
- **Audio Capture Driver:** Windows WASAPI Loopback (< 4 ms latency, 48 kHz -> 16 kHz polyphase resampled stream)
- **Inference Runtimes:** `sherpa-onnx` / ONNX Runtime INT8 (CPU), `CTranslate2` INT8 (CUDA 12.x)

---

## 1. Model Performance Matrix

| Model | Component | Execution Device | VRAM Footprint | Avg. Latency (ms) | Real-Time Factor (RTF) | Target Use-Case |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **SenseVoice-Small** | STT | **CPU (4 P-Cores)** | **0 MB VRAM** | **~35 ms** | **0.02x** | Low-latency live gaming & dialogue filtering |
| **Alibaba Paraformer** | STT | **CPU (4 P-Cores)** | **0 MB VRAM** | **~115 ms** | **0.07x** | High phonetic precision, CJK tonal speech |
| **NVIDIA Parakeet-TDT 0.6B** | STT | **CPU (4 P-Cores) / CUDA** | **0 MB / ~650 MB** | **~347 ms / ~35 ms** | **0.047x** | English transcription with auto-punctuation |
| **Whisper-Large-v3-Turbo** | STT | CUDA INT8 / FP16 | ~1.6 GB VRAM | ~180 ms | 0.12x | Quiet audio, broad multilingual vocabulary |
| **Meta NLLB-200 1.3B** | MT | **CUDA INT8** | **~1.5 GB VRAM** | **~60 ms** | — | Low-latency dialogue translation |
| **Google MADLAD-400 3B** | MT | **CUDA INT8** | **~3.2 GB** | **~200 ms** | — | Literary dialogue & idiomatic context |
| **Meta NLLB-200 3.3B** | MT | CUDA INT8 | ~3.1 GB VRAM | ~650 ms | — | Extended language coverage |

---

## 2. Speech Recognition (STT) Analysis: Acoustic Resilience & Latency

```text
Latency vs VRAM Distribution (STT Models):

SenseVoice-Small (CPU)  | [  35 ms ] ->     0 MB VRAM  (Zero GPU memory contention)
Paraformer-Large (CPU)  | [ 115 ms ] ->     0 MB VRAM  (Non-autoregressive stability)
Whisper-Turbo (CUDA)    | [ 180 ms ] -> 1,600 MB VRAM  (Shares GPU memory with game/OS)
```

### Key Technical Findings
1. **Asymmetric Offloading (Zero VRAM STT):**
   - Running **SenseVoice-Small** (`6.78% CER` on 18-segment CJK dialogue stress test) or **Paraformer-Large** (`3.75% CER`) on 4 CPU P-Cores avoids GPU memory contention completely.
2. **Background Music (BGM) Handling:**
   - **SenseVoice-Small** incorporates intrinsic audio event detection (AED) that suppresses instrumental background music without entering autoregressive hallucination loops.
   - **Paraformer-Large** uses non-autoregressive decoding, keeping latency predictable across longer utterances.

---

## 3. Neural Machine Translation (MT) Analysis

| Architecture | Model | Quantization | VRAM | Avg. Inference | SOV Syntax Quality | Idiom Handling |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **M2M / Seq2Seq** | Meta NLLB-200 1.3B | INT8 | ~1.5 GB | **~60 ms** | 8.8 / 10 | Direct, concise |
| **T5 Encoder-Decoder** | Google MADLAD-400 3B | INT8 | **~3.2 GB** | **~200 ms** | **9.4 / 10** | Contextual & idiomatic |
| **M2M / Seq2Seq** | Meta NLLB-200 3.3B | INT8 | ~3.1 GB | ~650 ms | 9.0 / 10 | Extended lexicon |

### Notes on MADLAD-400 3B Tuning
- **CTranslate2 INT8 Execution:** Runs roughly 3x faster than NLLB 3.3B on CTranslate2 (`~200–350 ms` per sentence depending on token count).
- **Repetition Guards:** Configured with `no_repeat_ngram_size=3` and `beam_size=2` to prevent T5 decoding loops on short utterances.

---

## 4. End-to-End Pipeline Profiles

> [!NOTE]
> **Latency Measurement Scope:** Values below represent **Post-VAD Pure Inference Latency** (elapsed time after VAD signals end-of-utterance until rendered on the HUD). Total perceived delay in live use also includes the selected **VAD Endpointing Window** (`0.40s` in Gaming mode or `0.75s` in Media/Anime mode).

### Profile 1: Fast Mode (Low-VRAM Gaming & Calls)
- **STT:** SenseVoice-Small (CPU Native)
- **MT:** Meta NLLB-200 1.3B (CUDA INT8)
- **Post-VAD Inference Latency:** **~95 ms** (SenseVoice ~35 ms + NLLB ~60 ms + UI ~4 ms)
- **VAD Endpointing Window:** `0.40s`
- **GPU VRAM Footprint:** **~1.5 GB** (leaves remaining VRAM on 4 GB cards available for OS compositing and lighter 3D titles / media)

### Profile 2: Literary Mode (Story Games, Visual Novels & Media)
- **STT:** Alibaba Paraformer / SenseVoice (CPU Native)
- **MT:** Google MADLAD-400 3B (CUDA INT8)
- **Post-VAD Inference Latency:** **~315 ms** (Paraformer ~115 ms + MADLAD ~200 ms)
- **VAD Endpointing Window:** `0.75s`
- **GPU VRAM Footprint:** **~3.2 GB**

### Profile 3: Pure CPU Mode (Systems Without Dedicated GPU)
- **STT:** SenseVoice-Small (ONNX CPU)
- **MT:** Meta NLLB-200 600M / 1.3B (CPU INT8)
- **Post-VAD Inference Latency:** **~240 ms**
- **VAD Endpointing Window:** `0.50s`
- **GPU VRAM Footprint:** **0 MB** (runs entirely in system RAM)

---

## 5. Language Pair Scope & Community Contributions

Initial stress tests focused on **Chinese and English** audio streams due to rapid syllable pacing, homophone density, and tonal acoustics. If you benchmark quantized `CTranslate2` or `ONNX` models on other language pairs (Japanese, Korean, German, Spanish, French, Russian, Arabic), please share reproducible logs in [Issue #1](https://github.com/TunahanBasri/GroundEar/issues/1).

---

## 6. Summary

By isolating speech recognition on CPU P-Cores and running INT8 `CTranslate2` translation on the GPU, **GroundEar achieves ~95–175 ms post-VAD inference latency on an RTX 3050 Ti (4 GB VRAM) + i7-12700H laptop**, providing a practical local desktop alternative without recurring cloud API costs.

---

## License

GroundEar is licensed under the **PolyForm Noncommercial License 1.0.0** — **Source-Available Community Edition**. See [`LICENSE`](../../LICENSE) for full terms.
