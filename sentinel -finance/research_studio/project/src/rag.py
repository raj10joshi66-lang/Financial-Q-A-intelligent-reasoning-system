"""Small retrieval wrapper exposing `retrieve_financial_doc` used by agents.

This reuses the `phase1_retrieval` helper when available.
"""
from typing import Optional
from pathlib import Path

try:
    from .phase1_retrieval import initialize_edge_memory
except Exception:
    initialize_edge_memory = None


_retriever = None


def get_retriever():
    global _retriever
    if _retriever is not None:
        return _retriever
    if initialize_edge_memory is None:
        raise ImportError("phase1_retrieval not available; install langchain/qdrant packages")
    _retriever = initialize_edge_memory()
    return _retriever


def retrieve_financial_doc(query: str, k: int = 1) -> str:
    """Return the top-k doc texts concatenated for the query.

    If retrieval is not available, returns a fallback summary based on query.
    """
    try:
        retriever = get_retriever()
        docs = retriever.get_relevant_documents(query)
        texts = [d.page_content for d in docs[:k]]
        return "\n---\n".join(texts)
    except Exception:
        # Fallback: echo query with a note
        return f"[RETRIEVAL FAILED - fallback] Could not retrieve documents for query: {query}"
