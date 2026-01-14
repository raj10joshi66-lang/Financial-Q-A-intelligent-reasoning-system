# Project Sentinel

Research artifact for a compact offline Edge reasoning system using a Qwen SLM and local vector memory (Qdrant).

## Structure

Sentinel_Project/
├── data/
│   ├── raw_pdfs/
│   ├── tuning_dataset.jsonl
│   └── vectordb/
├── models/
│   ├── base_qwen/
│   └── sentinel_lora/
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── generate_data.py
│   ├── phase1_loader.py
│   ├── phase2_engine.py
│   ├── phase3_train.py
│   └── app.py
├── requirements.txt
└── .env

## Quickstart

1. Create data:

    python src/generate_data.py

2. (Optional) Check base model loads:

    python src/phase1_loader.py

3. Train adapter (quick demo run):

    python src/phase3_train.py

4. Run the Streamlit demo:

    streamlit run src/app.py

Notes:
- This is a research scaffold. Some packages (e.g., `unsloth`) are experimental and may require additional setup.
- The Qdrant client in this repo uses a local path for on-disk persistence; tune paths in `src/config.py` or `.env`.

---

## Research Methodology & Benchmarking ✅

This project includes a small benchmarking suite to evaluate Sentinel across three research dimensions:

1. Correctness Metrics
   - **Faithfulness:** How much of the model's answer is grounded in the retrieved evidence (measured by `faithfulness_score`).
   - **Numerical Execution Accuracy:** Accuracy of numeric calculations (measured by `numerical_accuracy`).
   - **Traceability:** Fraction of reasoning steps that can be tied back to retrieved documents (measured by `traceability_score`).

2. Efficiency Metrics (Edge-focused)
   - **Tokens Per Second (TPS):** Throughput of the generator measured by `measure_tps`.
   - **Memory Footprint:** GPU/CPU memory checks with `memory_footprint` (target: <4GB for mobile/edge compatibility where feasible).

3. Mathematical framing
   - We formalize the multi-agent RAG process as state transitions S_{t+1} = δ(S_t, A_i) where agents (Retriever, Analyst) operate on a global state S.
   - The objective is to maximize P(C | Q, D) — the probability of producing a correct, traceable result for query Q and local corpus D.

### Files supporting benchmarking
- `src/metrics.py`: Implements faithfulness, numerical accuracy, TPS, memory footprint, and traceability heuristics.
- `src/evaluate.py`: Small evaluation harness to run the system against datasets (e.g., `data/tuning_dataset.jsonl`) and output aggregated metrics.
- `src/phase1_retrieval.py`: Edge-friendly initialization for Qdrant-based retrieval (used for experiments and the evaluation harness).
- `src/phase2_finetune.py`: PEFT/LoRA helper to apply low-rank adapters for reasoning alignment.
- `src/phase3_app.py`: `run_experiment` helper that composes the Retriever + Analyst graph and outputs traceable results.

### How to run a quick benchmark
1. Prepare data:

    python src/generate_data.py

2. Start a simple HF pipeline and use `evaluate` (example):

    # Example (pseudo):
    from transformers import pipeline
    pipe = pipeline('text-generation', model='Qwen/Qwen1.5-1.8B-Chat')

    from src.evaluate import evaluate_on_dataset
    report = evaluate_on_dataset(Path('data/tuning_dataset.jsonl'), lambda p, max_new_tokens: pipe(p, max_new_tokens=max_new_tokens))
    print(report)

---

If you'd like, I can: run a smoke benchmark on the synthetic tuning set, add integration tests that fail if faithfulness < 0.5, or add script hooks for FinQA/ConvFinQA evaluations (these require dataset download & preprocessing). Tell me which path to take next.
