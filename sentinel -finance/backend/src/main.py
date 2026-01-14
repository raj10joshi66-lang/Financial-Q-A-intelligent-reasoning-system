from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
# Support running the module directly in tests (no package context)
try:
    from .config import PROCESSED_DIR
except Exception:
    from dotenv import load_dotenv
    import os
    load_dotenv()
    # Default to the backend/data/processed inside this package
    here = os.path.dirname(__file__)
    PROCESSED_DIR = os.path.normpath(os.path.join(here, '..', 'data', 'processed'))

import os
app = FastAPI()

# Make sure folder exists and mount it
os.makedirs(PROCESSED_DIR, exist_ok=True)
app.mount("/sync", StaticFiles(directory=PROCESSED_DIR), name="sync")

@app.get("/")
def status():
    return {
        "status": "Sentinel Offline Bridge Running",
        "privacy": "Zero-Knowledge Architecture (No LLM running here)"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
