from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
# The system is intended to be fully offline by default. It supports an optional local SLM endpoint.
try:
    from langchain_core.messages import HumanMessage, SystemMessage
except Exception:
    # Simple fallback message containers for environments without langchain-core
    class HumanMessage:
        def __init__(self, content):
            self.content = content

    class SystemMessage(HumanMessage):
        pass

import time
try:
    from .config import SLM_URL, PROCESSED_DIR
except Exception:
    from dotenv import load_dotenv
    import os
    load_dotenv()
    SLM_URL = os.getenv('SLM_URL')
    PROCESSED_DIR = os.getenv('PROCESSED_DIR', './data/processed')

from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Sentinel Backend API")

# Simple local SLM client (optional)
class LocalSLM:
    def __init__(self, url: str):
        self.url = url

    def invoke(self, messages):
        try:
            import httpx
            payload = {"messages": [getattr(m, 'content', str(m)) for m in messages]}
            r = httpx.post(self.url, json=payload, timeout=10)
            try:
                j = r.json()
                content = j.get('content', r.text)
            except Exception:
                content = r.text
            return type('R', (), {'content': content})()
        except Exception as e:
            return type('R', (), {'content': f'(local SLM error: {e})'})()

# Mock fallback LLM used when no SLM is configured
class _FallbackLLM:
    def invoke(self, messages):
        return type('R', (), {'content': '(mocked) Monolith baseline response: local SLM not configured.'})()

# Choose LLM implementation: local SLM if SLM_URL is set, otherwise a mocked fallback
monolith_llm = LocalSLM(SLM_URL) if SLM_URL else _FallbackLLM()

# Ensure processed dir exists (tests and CI may run before assets are created)
import os
os.makedirs(PROCESSED_DIR, exist_ok=True)

# Mount processed dir to serve the mobile knowledge pack
app.mount("/sync", StaticFiles(directory=PROCESSED_DIR), name="sync")

class BenchmarkRequest(BaseModel):
    query: str

@app.post("/research/monolith_baseline")
async def get_monolith_metrics(request: BenchmarkRequest):
    start = time.time()

    # Run monolith inference via local SLM (or mocked fallback)
    msg = [SystemMessage(content="You are a financial expert."), HumanMessage(content=request.query)]
    response = monolith_llm.invoke(msg)
    latency = (time.time() - start) * 1000

    return {
        "answer": getattr(response, 'content', str(response)),
        "latency_ms": latency,
        "privacy_risk": "LOW (Local SLM)." if SLM_URL else "LOW (Mocked).",
        "cost_estimate": 0.0
    }


@app.get("/research/download_knowledge")
def download_knowledge():
    return {"url": "http://10.0.2.2:8000/static/sentinel_quantized.zip"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
