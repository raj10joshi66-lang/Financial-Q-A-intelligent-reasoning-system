"""Agents and LLM helper for Sentinel Research Suite.

Implements get_llm(), researcher_tool, analyst_tool.
Provides safe fallbacks when external LLM or Qdrant are not available.
"""
from typing import List

try:
    from langchain_core.messages import HumanMessage
except Exception:
    class HumanMessage:
        def __init__(self, content):
            self.content = content

# Lightweight fallback LLM
class _FallbackLLM:
    def invoke(self, messages: List[object]):
        text = ''
        if isinstance(messages, list):
            text = ' '.join(getattr(m, 'content', str(m)) for m in messages)
        else:
            text = getattr(messages, 'content', str(messages))
        # Simple heuristic reply
        tl = text.lower()
        if 'debt' in tl or 'ratio' in tl or 'calculate' in tl:
            return type('R', (), {'content': 'ROUTE: Analyst'})()
        if 'find' in tl or 'retrieve' in tl or 'report' in tl:
            return type('R', (), {'content': 'ROUTE: Researcher'})()
        if 'risk' in tl:
            return type('R', (), {'content': 'ROUTE: Risk_Officer'})()
        return type('R', (), {'content': 'ROUTE: FINISH'})()


def get_llm():
    # In a full setup, replace with an Ollama/vLLM client here
    try:
        from ollama import Ollama  # optional
        client = Ollama()
        return client
    except Exception:
        return _FallbackLLM()


# Researcher tool: run retrieval
def researcher_tool(query: str) -> str:
    try:
        from .rag_engine import get_retriever
        retriever = get_retriever()
        docs = retriever.get_relevant_documents(query)
        return '\n---\n'.join(d.page_content for d in docs)
    except Exception:
        return f"[RETRIEVAL FALLBACK] Could not fetch docs for: {query}"


# Analyst tool: simple calculation helper
import re

NUM_REGEX = re.compile(r"[-+]?[0-9]*\.?[0-9]+")

def analyst_tool(text: str) -> str:
    # naive numeric extraction and ratio calculation
    nums = [float(x) for x in NUM_REGEX.findall(text.replace('$', ''))]
    if len(nums) >= 2:
        debt = nums[-2]
        equity = nums[-1] if nums[-1] != 0 else 1.0
        d2e = round(debt / equity, 6)
        return f"Debt: {debt}; Equity: {equity}; Debt/Equity: {d2e}"
    return "Insufficient numeric info to compute ratios." 
