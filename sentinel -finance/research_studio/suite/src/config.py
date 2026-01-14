from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
SYNTHETIC_DIR = DATA_DIR / "synthetic_reports"
VECTOR_DB = DATA_DIR / "vectordb"
TRAIN_PATH = DATA_DIR / "train_dataset.jsonl"
BENCHMARK_CSV = DATA_DIR / "benchmark_logs.csv"

# Model config
BASE_MODEL = "Qwen/Qwen2.5-3B-Instruct"  # recommended sub-7B SLM
ADAPTER_DIR = BASE_DIR / ".." / "models" / "sentinel_adapter"

# Embedding model (edge friendly)
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Runtime
DEFAULT_DEVICE = "cpu"
