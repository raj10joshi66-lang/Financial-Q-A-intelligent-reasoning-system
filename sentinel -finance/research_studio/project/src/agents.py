"""Specialist agents and a Supervisor node for the StateGraph orchestration.

Implements `get_supervisor_node`, `researcher_node`, `quant_node`, `risk_node`.
Includes safe fallbacks if langchain_core or local LLM is not available.
"""
from typing import Dict

# Try to use a local OpenAI-compatible client; otherwise provide a simple fallback
try:
    from langchain_core.messages import SystemMessage, HumanMessage
except Exception:
    class SystemMessage:
        def __init__(self, content):
            self.content = content

    class HumanMessage:
        def __init__(self, content):
            self.content = content

# LLM shim
class _FallbackLLM:
    def invoke(self, messages):
        # messages can be a list (System + Human messages) or a single message
        text = ''
        if isinstance(messages, list):
            text = ' '.join(getattr(m, 'content', str(m)) for m in messages)
        else:
            text = getattr(messages, 'content', str(messages))
        # Very naive routing reply for supervisor decisions
        tl = text.lower()
        if 'ratio' in tl or 'calculate' in tl or 'cagr' in tl:
            return type('R', (), {'content': 'Decide: Quant'})()
        if 'cash' in tl or 'find' in tl or 'document' in tl or 'retrieve' in tl:
            return type('R', (), {'content': 'Decide: Researcher'})()
        if 'risk' in tl or 'breach' in tl or 'default' in tl:
            return type('R', (), {'content': 'Decide: Risk_Officer'})()
        return type('R', (), {'content': 'Decide: FINISH'})()

# Prefer a configurable local SLM endpoint; otherwise use a safe fallback
import os
SLM_URL = os.getenv('SLM_URL')

class LocalSLMWrapper:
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

if SLM_URL:
    LLM = LocalSLMWrapper(SLM_URL)
else:
    LLM = _FallbackLLM()

from .rag import retrieve_financial_doc
from .tools import calculate_liquidity_ratios


def get_supervisor_node():
    """Return a function compatible with StateGraph that chooses the next agent."""
    system_prompt = (
        "You are the Supervisor. Manage the workers: [Researcher, Quant, Risk_Officer].\n"
        "1. Researcher: use when data is needed.\n"
        "2. Quant: use to compute ratios.\n"
        "3. Risk_Officer: use to validate risk.\n"
        "Return 'FINISH' when complete."
    )

    def supervisor_fn(state: Dict):
        messages = [SystemMessage(system_prompt)]
        # include any recent messages
        for m in state.get('messages', []):
            messages.append(HumanMessage(m.content if hasattr(m, 'content') else str(m)))
        # Request a routing decision
        response = LLM.invoke(messages)
        content = getattr(response, 'content', str(response)).lower()
        if 'research' in content:
            return {'next': 'Researcher'}
        if 'quant' in content or 'calculate' in content or 'ratio' in content:
            return {'next': 'Quant'}
        if 'risk' in content or 'risk_officer' in content or 'risk' in content:
            return {'next': 'Risk_Officer'}
        return {'next': 'FINISH'}

    return supervisor_fn


def researcher_node(state: Dict):
    last_msg = state.get('messages', [])[-1] if state.get('messages') else None
    query = getattr(last_msg, 'content', str(last_msg)) if last_msg is not None else ''
    evidence = retrieve_financial_doc(query or 'Retrieve relevant financial facts')
    return {'messages': [HumanMessage(f'EVIDENCE FOUND: {evidence}')]} 


def quant_node(state: Dict):
    last_msg = state.get('messages', [])[-1] if state.get('messages') else None
    query = getattr(last_msg, 'content', str(last_msg)) if last_msg is not None else ''
    result = calculate_liquidity_ratios(query or 'Cash: $12M; Debt: $85M')
    return {'messages': [HumanMessage(f'CALCULATION RESULT: {result}')]}


def risk_node(state: Dict):
    # Very simple heuristic risk assessment
    last_msg = state.get('messages', [])[-1] if state.get('messages') else None
    text = getattr(last_msg, 'content', str(last_msg)) if last_msg is not None else ''
    score = 'High Risk' if 'debt' in text.lower() or 'breach' in text.lower() else 'Low/Medium Risk'
    return {'messages': [HumanMessage(f'RISK ASSESSMENT: {score}')]}
