import streamlit as st
import time
from src.graph import app as sentinel_app
from src.instrumentation import start_metrics_server, REQUEST_LATENCY, TRACE_DEPTH, TOKEN_USAGE, REQUEST_COUNT

try:
    from langchain_core.messages import HumanMessage
except Exception:
    class HumanMessage:
        def __init__(self, content):
            self.content = content

from src.generator import generate_synthetic_data
from src.rag_engine import setup_vector_db

# --- START METRICS SERVER ---
if "metrics_started" not in st.session_state:
    start_metrics_server()
    st.session_state.metrics_started = True

st.set_page_config(page_title="Sentinel: Edge Research Lab", layout="wide")

# Sidebar
st.sidebar.title("🛡️ Sentinel Control")
if st.sidebar.button("1. Generate Synthetic Data"):
    generate_synthetic_data()
    st.sidebar.success("Data Generated!")

if st.sidebar.button("2. Index to Qdrant (Local)"):
    setup_vector_db()
    st.sidebar.success("Vector DB Ready!")

# Main
st.title("Sentinel: Multi-Agent Financial Reasoning (Offline)")
st.markdown("""
**Research Claim:** A sub-7B SLM can perform complex reasoning via Supervisor orchestration.
**Status:** 🟢 Offline | **Memory:** Qdrant (Local) | **Model:** Qwen-2.5-3B
""")

if 'messages' not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

# --- CHAT LOOP WITH METRICS ---
user_input = st.chat_input("Ask a financial question (e.g., 'Analyze the risk for Wayne Enterprises')")

if user_input:
    REQUEST_COUNT.inc()
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        trace_steps = 0

        # 2. Measure Latency Context
        with REQUEST_LATENCY.time():
            try:
                inputs = {"messages": [HumanMessage(content=user_input)], "trace_depth": 0}

                if hasattr(sentinel_app, 'stream'):
                    for event in sentinel_app.stream(inputs):
                        for key, value in event.items():
                            trace_steps += 1
                            TRACE_DEPTH.set(trace_steps)
                            agent_msg = value['messages'][-1].content

                            if 'Final Answer' in agent_msg:
                                full_response = agent_msg
                            else:
                                with st.expander(f"🔄 Agent Trace: {key}", expanded=True):
                                    st.write(agent_msg)
                else:
                    out = sentinel_app.invoke(inputs)
                    full_response = '\n'.join(getattr(m, 'content', str(m)) for m in out.get('messages', []))
            except Exception as e:
                st.error(f"Error: {e}")

        latency = time.time() - start_time if 'start_time' in locals() else 0.0

        # Simulate token count (approx 1.3 tokens per word)
        token_est = len(full_response.split()) * 1.3 if full_response else 0
        TOKEN_USAGE.inc(token_est)

        final_output = full_response if full_response else "Analysis Complete."
        message_placeholder.markdown(f"**Conclusion:**\n{final_output}")

        st.success(f"""
        **Research Telemetry:**
        - ⏱️ **Latency:** {latency:.2f}s
        - 🔗 **Trace Depth:** {trace_steps} steps
        - 🧠 **Est. Tokens:** {int(token_est)}
        """)

    st.session_state.messages.append({"role": "assistant", "content": final_output})
