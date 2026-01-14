import streamlit as st
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
from langchain_huggingface import HuggingFacePipeline
from peft import PeftModel
from .phase2_engine import setup_rag_system, build_sentinel_graph
from .config import BASE_MODEL

# --- CONFIG ---
st.set_page_config(page_title="Sentinel AI", layout="wide")
BASE_MODEL = BASE_MODEL
ADAPTER_PATH = "models/sentinel_lora_final"

# --- CACHED MODEL LOADER (OFFLINE MODE) ---
@st.cache_resource
def load_sentinel_system():
    # 1. Load Base
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        torch_dtype=torch.float16,
        device_map="auto"
    )

    # 2. Load Fine-Tuned Adapters (PEFT)
    try:
        model = PeftModel.from_pretrained(base_model, ADAPTER_PATH)
        status = "🟢 Fine-Tuned Sentinel Active"
    except Exception:
        model = base_model
        status = "🟡 Base Model (Adapters not found)"

    # 3. Create Pipeline
    pipe = pipeline("text-generation", model=model, tokenizer=tokenizer, max_new_tokens=256)
    llm = HuggingFacePipeline(pipeline=pipe)

    # 4. Build Graph
    retriever = setup_rag_system() # Reloads Qdrant
    app = build_sentinel_graph(llm, retriever)

    return app, status

# --- UI LAYOUT ---
st.title("🛡️ Sentinel: Edge Financial Intelligence")
app_graph, model_status = load_sentinel_system()

st.sidebar.header("System Status")
st.sidebar.markdown(f"**Model:** Qwen 1.8B (SLM)")
st.sidebar.markdown(f"**Mode:** {model_status}")
st.sidebar.markdown("**Memory:** Qdrant Local")

# --- EXPERIMENT AREA ---
st.subheader("Financial Stress Test Experiment")
st.info("Scenario: Techno-Core Inc. is facing a liquidity crisis. Ask Sentinel to assess the risks.")

query = st.text_input("Enter Query:", "What is the immediate liquidity risk for Techno-Core?")

if st.button("Run Analysis"):
    with st.spinner("Sentinel Agents working..."):
        # Run LangGraph
        result = app_graph.invoke({"question": query, "context": [], "analysis": ""})

        # Display Results
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📂 Retrieved Evidence")
            for i, doc in enumerate(result['context']):
                st.warning(f"📄 Excerpt {i+1}: {doc[:200]}...")

        with col2:
            st.markdown("### 🤖 Sentinel Analysis")
            st.success(result['analysis'])

# Footer
st.markdown("---")
st.caption("Running entirely offline on local hardware.")
