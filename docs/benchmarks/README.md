# GroundEar Performance & Inference Benchmarks

This directory contains quantitative and qualitative evaluations of real-time speech recognition (STT) and neural machine translation (MT) under consumer laptop hardware constraints.

## Benchmark Objectives

1. **Low-VRAM Feasibility:** Evaluate real-time speech translation on an entry-level laptop GPU (NVIDIA RTX 3050 Ti with a strict 4 GB VRAM cap) without CUDA out-of-memory failures.
2. **Acoustic Noise & BGM Resilience:** Compare SenseVoice, Paraformer, Parakeet-TDT, and Whisper under background game audio, instrumental soundtracks, and rapid dialogue.
3. **End-to-End Pipeline Profiles:** Document latency and VRAM trade-offs across Fast, Literary, and CPU-Only configurations.

## Contents

- **[`benchmark_report.md`](benchmark_report.md)**: Detailed latency, Real-Time Factor (RTF), VRAM footprint, and error-rate measurements across supported STT and MT engines.
