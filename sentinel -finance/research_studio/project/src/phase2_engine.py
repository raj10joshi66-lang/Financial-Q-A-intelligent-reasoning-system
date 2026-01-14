import os
from typing import TypedDict, List
from pathlib import Path

# LangChain + Qdrant components
try:
    from langchain_community.document_loaders import TextLoader
except Exception:
    # fallback to a simple loader
    class TextLoader:
        def __init__(self, path):
            self.path = path
        def load(self):
            with open(self.path, 'r') as f:
                return [type('D', (), {'page_content': f.read()})()]

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

from langgraph.graph import StateGraph, END
from transformers import pipeline
from langchain_huggingface import HuggingFacePipeline

from .config import EMBEDDING_MODEL, QDRANT_PATH

# --- 1. SETUP LOCAL VECTOR MEMORY (QDRANT) ---
VECTOR_DB_PATH = QDRANT_PATH


def setup_rag_system():
    # Ingest Data
    loader = TextLoader(str(Path(__file__).resolve().parents[1] / "data" / "raw_pdfs" / "technocore_report.txt"))
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    splits = splitter.split_documents(docs)

    # Embeddings
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    # Local Qdrant (On-Disk for Edge usage)
    client = QdrantClient(path=str(VECTOR_DB_PATH))
    vectorstore = QdrantVectorStore.from_documents(
        splits,
        embeddings,
        collection_name="financial_context",
        client=client,
    )

    # Return a retriever
    return vectorstore.as_retriever(search_kwargs={"k": 2})


# --- 2. SETUP MODEL PIPELINE ---
def get_llm_pipeline(model, tokenizer):
    pipe = pipeline(
        "text-generation",
        model=model,
        tokenizer=tokenizer,
        max_new_tokens=200,
        temperature=0.3,
        return_full_text=False
    )
    return HuggingFacePipeline(pipeline=pipe)


# --- 3. MULTI-AGENT GRAPH ---
class AgentState(TypedDict):
    question: str
    context: List[str]
    analysis: str


def build_sentinel_graph(llm, retriever):

    # Agent 1: The Retriever
    def retrieve_node(state: AgentState):
        print("🔍 Sentinel Agent: Scanning Internal Documents...")
        try:
            docs = retriever.get_relevant_documents(state["question"])
        except Exception:
            # some retrievers are callable
            docs = retriever(state["question"]) if callable(retriever) else []
        return {"context": [d.page_content for d in docs]}

    # Agent 2: The Analyst (Uses Qwen)
    def reason_node(state: AgentState):
        print("🧠 Sentinel Agent: Reasoning on Edge Device...")
        context_str = "\n".join(state.get("context", []))

        # Zero-shot Prompting for now (Phase 3 will improve this with LoRA)
        prompt = f"""<|im_start|>system
You are a financial risk officer. Use the context to answer.
<|im_end|>
<|im_start|>user
Context: {context_str}

Question: {state['question']}
<|im_end|>
<|im_start|>assistant
"""

        response = llm(prompt)
        # HuggingFacePipeline returns a list of outputs; normalize
        if isinstance(response, list):
            out = response[0].get('generated_text') if isinstance(response[0], dict) else str(response)
        else:
            out = str(response)
        return {"analysis": out}

    # Graph Definition
    workflow = StateGraph(AgentState)
    workflow.add_node("retriever", retrieve_node)
    workflow.add_node("analyst", reason_node)

    workflow.set_entry_point("retriever")
    workflow.add_edge("retriever", "analyst")
    workflow.add_edge("analyst", END)

    return workflow.compile()
