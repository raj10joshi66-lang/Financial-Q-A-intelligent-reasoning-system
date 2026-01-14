# Sentinel Research Suite

Research-grade implementation to prove Reasoning Density, Trace Depth, and Offline Efficiency using a sub-7B SLM (Qwen-2.5-3B-Instruct recommended).

Structure:

Sentinel_Research_Suite/
├── data/
│   ├── synthetic_reports/
│   ├── train_dataset.jsonl
│   ├── vectordb/
│   └── benchmark_logs.csv
├── models/
│   ├── base/
│   └── sentinel_adapter/
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── generator.py
│   ├── rag_engine.py
│   ├── agents.py
│   ├── graph.py
│   └── benchmark.py
├── app.py
├── train.py
├── requirements.txt
└── .env

Quickstart:

1. Generate synthetic dataset:

    python -m src.generator

2. Build the vector DB (Qdrant must be available locally):

    python -c "from src.rag_engine import setup_vector_db; setup_vector_db()"

3. (Optional) Train adapter:

    python train.py

4. Run the offline demo:

    streamlit run app.py

Benchmarking:

    python -m src.benchmark

---

Deployment (Docker + Grafana + Prometheus) 🧰

This project includes a full offline deployment stack using Docker Compose. The stack runs the Streamlit app, Qdrant (local vector DB), Prometheus (metrics scraper), and Grafana (dashboard).

1. Build and launch (from project root):

    docker-compose up --build

2. Access services:

- Sentinel App (Streamlit): http://localhost:8501
- Prometheus UI: http://localhost:9090
- Grafana UI: http://localhost:3000 (admin/admin)

3. Grafana setup:

- Add a Prometheus data source with URL: http://prometheus:9090
- Create a Dashboard and add panels using these example queries:
  - Latency: rate(sentinel_request_latency_seconds_sum[1m]) / rate(sentinel_request_latency_seconds_count[1m])
  - Trace Depth: sentinel_trace_depth
  - Throughput: rate(sentinel_tokens_total[1m])

Notes:
- The Streamlit app starts a Prometheus metrics server on port 8000; Prometheus scrapes it every 2s by default.
- The Docker Compose stack mounts `./data` and `./models` so you can persist Qdrant and model artifacts.

Notes:
- This suite is research-oriented and contains fallbacks so you can run dry experiments without a local model server.
- For full realism, run a local model server (Ollama, vLLM, etc.) and ensure Qdrant is available on disk.
Android Port (SentinelEdge) 🚀

An Android-native port of Sentinel is included under `android/SentinelEdge`. This is a minimal native implementation that:
- Runs entirely on-device (models and data remain inside the APK / device storage)
- Replaces LangGraph orchestration with Kotlin coroutines + a supervisor loop
- Replaces Qdrant with an in-memory VectorMemory (placeholder) or optional TFLite embedding + ANN

See `android/SentinelEdge/ANDROID_README.md` for run steps, model sideload instructions, and next steps for a production-ready on-device experiment.
