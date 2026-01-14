from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
try:
    from langchain_openai import ChatOpenAI
except Exception:
    ChatOpenAI = None

try:
    from langchain_core.messages import HumanMessage, SystemMessage
except Exception:
    # Simple fallback message containers for tests without langchain-core
    class HumanMessage:
        def __init__(self, content):
            self.content = content

    class SystemMessage(HumanMessage):
        pass
import time
# Import config via relative import when used as package; otherwise fall back to env vars for tests
try:
    from .config import OPENAI_API_KEY
except Exception:
    from dotenv import load_dotenv
    import os
    load_dotenv()
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

app = FastAPI(title="Sentinel Backend API")
monolith_llm = None
if OPENAI_API_KEY:
    monolith_llm = ChatOpenAI(model="gpt-4", api_key=OPENAI_API_KEY)

class BenchmarkRequest(BaseModel):
    query: str

@app.post("/research/monolith_baseline")
async def get_monolith_metrics(request: BenchmarkRequest):
    start = time.time()
    # If OpenAI key is missing we return a mocked response for CI/dev convenience
    if monolith_llm is None:
        # Simulate a latency and return a canned reply
        latency = (time.time() - start) * 1000
        return {
            "answer": "(mocked) Monolith baseline response: OpenAI API key not configured.",
            "latency_ms": latency,
            "privacy_risk": "HIGH (Data left device)",
            "cost_estimate": 0.03
        }

    msg = [SystemMessage(content="You are a financial expert."), HumanMessage(content=request.query)]
    response = monolith_llm.invoke(msg)
    latency = (time.time() - start) * 1000

    return {
        "answer": response.content,
        "latency_ms": latency,
        "privacy_risk": "HIGH (Data left device)",
        "cost_estimate": 0.03
    }

@app.get("/research/download_knowledge")
def download_knowledge():
    return {"url": "http://10.0.2.2:8000/static/sentinel_quantized.zip"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
