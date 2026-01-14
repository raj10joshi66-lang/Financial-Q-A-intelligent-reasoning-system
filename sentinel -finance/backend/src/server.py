from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import time
from .config import OPENAI_API_KEY

app = FastAPI(title="Sentinel Backend API")
monolith_llm = ChatOpenAI(model="gpt-4", api_key=OPENAI_API_KEY)

class BenchmarkRequest(BaseModel):
    query: str

@app.post("/research/monolith_baseline")
async def get_monolith_metrics(request: BenchmarkRequest):
    start = time.time()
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
