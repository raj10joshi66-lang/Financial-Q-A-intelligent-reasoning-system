"""Supervisor architecture wiring the StateGraph workflow for Sentinel."""
from typing import TypedDict, List
from langgraph.graph import StateGraph, END

from .agents import get_supervisor_node, researcher_node, quant_node, risk_node


class AgentState(TypedDict):
    messages: List[object]
    next: str


workflow = StateGraph(AgentState)

workflow.add_node("Supervisor", get_supervisor_node())
workflow.add_node("Researcher", researcher_node)
workflow.add_node("Quant", quant_node)
workflow.add_node("Risk_Officer", risk_node)

# Roundtrip edges back to Supervisor
workflow.add_edge("Researcher", "Supervisor")
workflow.add_edge("Quant", "Supervisor")
workflow.add_edge("Risk_Officer", "Supervisor")

conditional_map = {
    "Researcher": "Researcher",
    "Quant": "Quant",
    "Risk_Officer": "Risk_Officer",
    "FINISH": END
}

# Note: add_conditional_edges accepts a function that returns the next key
workflow.add_conditional_edges("Supervisor", lambda state: state.get('next', ''), conditional_map)

workflow.set_entry_point("Supervisor")
app = workflow.compile()
