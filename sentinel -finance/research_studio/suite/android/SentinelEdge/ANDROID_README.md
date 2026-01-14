SentinelEdge Android Port

This folder contains a minimal Android Studio project scaffold to run a fully-offline Sentinel edge experiment.

Quick notes:
- Project: `SentinelEdge` (module `app`)
- Package: `com.sentinel.ai`

Requirements:
- Android Studio (Chipmunk or newer recommended)
- SDK: compileSdk 34, minSdk 26
- Kotlin 1.9+

How to run locally (device/emulator):
1. Open `SentinelEdge` in Android Studio.
2. Connect an Android device (API 26+) or launch an emulator with GPU support.

Model sideload (example):
- Download a mobile-optimized LLM binary (e.g., `gemma-2b-it-gpu-int4.bin`).
- Push to device: `adb push gemma-2b-it-gpu-int4.bin /data/local/tmp/` (requires device with sufficient storage and GPU runtime).
- In the app code `LLMEngine.initModel()` expects the model at `/data/local/tmp/`.

Notes & limitations:
- This repo contains a placeholder use of MediaPipe Tasks GenAI. The exact API and model packaging depend on which on-device runtime you choose (MediaPipe, TFLite-LLM, Gemma runtime, etc.).
- For real on-device LLM inference you must convert/quantize the model to an Android-supported format and include the appropriate runtime libs.
- The VectorMemory here is a lightweight in-memory store intended for demonstration purposes; replace with TFLite embeddings + nearest-neighbor search for realistic experiments.

Security & Data Sovereignty:
- All data and model artifacts remain on-device; no network calls are required in the default configuration.

If you want, I can:
- Add Gradle tasks to produce a signed debug APK.
- Add TFLite embedding + ANN (HNSW) wrapper to VectorMemory.
- Add an instrumentation / telemetry Android service to export local metrics (e.g., to a local Prometheus gateway) — note this requires network or local collection.
