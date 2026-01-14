from typing import TypedDict, List

try:
    from langgraph.graph import StateGraph, END
    _HAS_LANGGRAPH = True
except Exception:
    _HAS_LANGGRAPH = False

try:
    from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
except Exception:
    class HumanMessage:
        def __init__(self, content):
            self.content = content

from .agents import get_llm, researcher_tool, analyst_tool


class AgentState(TypedDict):
    messages: List[object]
    next_step: str
    trace_depth: int


def supervisor_node(state: AgentState):
    llm = get_llm()
    messages = state.get('messages', [])
    last_msg = messages[-1].content.lower() if messages else ''
    current_depth = state.get('trace_depth', 0)

    if 'final answer' in last_msg or current_depth > 5:
        return {'next_step': 'FINISH', 'trace_depth': current_depth}

    if 'calculate' in last_msg or 'ratio' in last_msg:
        return {'next_step': 'Analyst', 'trace_depth': current_depth + 1}
    elif 'risk' in last_msg or 'report' in last_msg or 'find' in last_msg:
        return {'next_step': 'Researcher', 'trace_depth': current_depth + 1}
    else:
        return {'next_step': 'Analyst', 'trace_depth': current_depth + 1}


def researcher_node(state: AgentState):
    query = state['messages'][-1].content
    print(f"   [Researcher] Searching Qdrant for: {query[:30]}...")
    result = researcher_tool(query)
    return {'messages': [HumanMessage(content=f"Evidence Found: {result}")]}


def analyst_node(state: AgentState):
    query = state['messages'][-1].content
    print(f"   [Analyst] Computing Logic...")
    result = analyst_tool(query)
    return {'messages': [HumanMessage(content=f"Final Answer: {result}")]}


if _HAS_LANGGRAPH:
    workflow = StateGraph(AgentState)
    workflow.add_node('Supervisor', supervisor_node)
    workflow.add_node('Researcher', researcher_node)
    workflow.add_node('Analyst', analyst_node)

    workflow.set_entry_point('Supervisor')

    conditional_map = {
        'Researcher': 'Researcher',
        'Analyst': 'Analyst',
        'FINISH': END
    }

    workflow.add_conditional_edges('Supervisor', lambda s: s['next_step'], conditional_map)
    workflow.add_edge('Researcher', 'Supervisor')
    workflow.add_edge('Analyst', 'Supervisor')

    try:
        app = workflow.compile()
    except Exception:
        class _FallbackApp:
            def invoke(self, state):
                q = state.get('messages', [HumanMessage('')])[-1].content
                return {'trace_depth': 1, 'messages': [HumanMessage(content=f'[SIM] Answer for: {q}')]}
        app = _FallbackApp()
else:
    # langgraph not available: provide a simple fallback app
    class _FallbackApp:
        def invoke(self, state):
            q = state.get('messages', [HumanMessage('')])[-1].content
            # Simple orchestrated simulation: Researcher -> Analyst -> FINISH
            r = researcher_tool(q)
            a = analyst_tool(r)
            final = f"Evidence: {r}\nResult: {a}"
            return {'trace_depth': 3, 'messages': [HumanMessage(content=final)]}

    app = _FallbackApp()
