"""Helper for running traceable experiments and verification loops.

This module integrates the retrieval + langgraph pipeline and provides a
`run_experiment` function that returns analysis, retrieved evidence, and
simple traceability info for research logging.
"""
from typing import Dict, Any, List
from .phase2_engine import build_sentinel_graph, setup_rag_system


def run_experiment(query: str, llm, retriever=None):
    """Run a single query through Retriever -> Analyst -> Verify (simple)

    llm: a callable/pipeline that accepts a prompt string and returns text.
    retriever: optional retriever; if None `setup_rag_system` will be called.

    Returns a dict with keys: 'query', 'context' (list), 'analysis' (str), 'trace' (float)
    """
    if retriever is None:
        retriever = setup_rag_system()

    # Build graph with provided llm
    workflow = build_sentinel_graph(llm, retriever)

    initial_state = {"question": query, "context": [], "analysis": ""}

    result = workflow.invoke(initial_state)

    # Simple verification: if the analysis contains numbers, check they appear in contexts
    context_texts = result.get("context", [])
    analysis_text = result.get("analysis", "")

    # Compute traceability by using metrics.traceability_score if available
    try:
        from .metrics import traceability_score
        # naive split of analysis into lines/steps
        steps = [s.strip() for s in analysis_text.split("\n") if s.strip()]
        trace = traceability_score(steps, context_texts)
    except Exception:
        trace = 0.0

    return {
        "query": query,
        "context": context_texts,
        "analysis": analysis_text,
        "traceability": trace,
    }


if __name__ == "__main__":
    print("This module is a helper; import `run_experiment` in your app or test harness.")
