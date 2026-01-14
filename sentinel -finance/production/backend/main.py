from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from indexer import generate_mobile_knowledge_base
import os

app = FastAPI()

# Ensure static dir exists
os.makedirs("static", exist_ok=True)

@app.on_event("startup")
async def startup_event():
    # For demo: auto-generate knowledge base if not present
    kb_path = "static/sentinel_knowledge_v1.json"
    if not os.path.exists(kb_path):
        generate_mobile_knowledge_base(kb_path)

# Mount static for direct downloads
app.mount("/downloads", StaticFiles(directory="static"), name="downloads")

@app.get("/sync/check")
def check_update():
    kb_path = "static/sentinel_knowledge_v1.json"
    if not os.path.exists(kb_path):
        generate_mobile_knowledge_base(kb_path)
    size = os.path.getsize(kb_path)

    return {
        "latest_version": "1.0",
        "download_url": "http://10.0.2.2:8000/downloads/sentinel_knowledge_v1.json",
        "size_bytes": size,
        "changelog": "Generated synthetic knowledge pack"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
