# 📊 GroundEar Performance & Scientific Benchmarks

This directory contains quantitative and qualitative performance reports evaluating real-time speech recognition (STT) and neural machine translation (MT) under real-world acoustic stress.

## 🎯 Benchmark Objectives

1. **Edge-Hardware Feasibility:** Prove that high-accuracy real-time speech translation is feasible on laptops with entry-level GPUs (e.g., RTX 3050 Ti with a strict 4 GB VRAM budget) without dropping gaming frames.
2. **Acoustic Noise & BGM Resilience:** Compare SenseVoice, Paraformer, Parakeet-TDT, and Whisper under loud game sound effects, instrumental soundtrack crescendos, and rapid dialogue.
3. **End-to-End Pipeline Profiles:** Document latency and VRAM trade-offs across Fast Gaming, Literary/Cinematic, and Pure CPU Edge configurations.

## 📂 Contents

- **[`benchmark_report.md`](benchmark_report.md)**: Detailed quantitative and qualitative analysis comparing latency, Real-Time Factor (RTF), VRAM footprint, and hallucination rates across STT and MT engines.
