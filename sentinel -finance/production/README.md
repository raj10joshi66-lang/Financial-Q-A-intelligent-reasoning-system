# Sentinel Production: Knowledge Refinery + Android App

This repository contains a minimal Knowledge Refinery (backend) that generates mobile-optimized knowledge packs and an Android app that downloads and uses them offline.

Structure

Sentinel_Production/
├── backend/
│   ├── raw_data/              # Place 10-K PDFs here
│   ├── main.py                # FastAPI Server (serves /sync/check and static downloads)
│   ├── indexer.py             # Generates mobile-optimized knowledge JSON (>= 10k tokens)
│   └── requirements.txt
├── android/                   # Reference to Android project (use Sentinel_Research_Suite/android/SentinelEdge or copy it here)
└── README.md

Quickstart (Backend)

1. Create a virtualenv and install requirements:

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

2. Generate knowledge pack (or let server generate on startup):

    python indexer.py

3. Run the server:

    uvicorn main:app --reload --host 0.0.0.0 --port 8000

From Android Emulator (10.0.2.2) the app can access `http://10.0.2.2:8000/sync/check` and download `/downloads/sentinel_knowledge_v1.json`.

Notes

- `indexer.py` generates synthetic data until it reaches at least 10,000 tokens to support experiments with sub-7B SLMs.
- For production, replace the synthetic generator with PDF ingestion + embedding generation (sentence-transformers) and mobile quantized embeddings + ANN index.
