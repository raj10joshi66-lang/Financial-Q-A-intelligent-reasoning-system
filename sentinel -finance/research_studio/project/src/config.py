from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
VECTOR_DB = DATA_DIR / "vectordb"

# Models
BASE_MODEL = "Qwen/Qwen1.5-1.8B-Chat"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# Training
TUNING_DATA_PATH = DATA_DIR / "tuning_dataset.jsonl"

# Qdrant
QDRANT_PATH = VECTOR_DB
