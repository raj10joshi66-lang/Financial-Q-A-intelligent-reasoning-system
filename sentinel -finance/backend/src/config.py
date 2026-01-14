import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

# Local SLM (optional): point this to your local SLM HTTP endpoint to enable on-prem inference
SLM_URL = os.getenv("SLM_URL")  # e.g., http://localhost:8000/v1
USE_CLOUD_LLM = os.getenv("USE_CLOUD_LLM", "false").lower() in ("1", "true", "yes")

# File paths (relative to repository root when run from backend/)
BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = os.getenv("RAW_DATA_DIR", str(BASE_DIR / "data" / "raw_pdfs"))
PROCESSED_DIR = os.getenv("PROCESSED_DIR", str(BASE_DIR / "data" / "processed"))
