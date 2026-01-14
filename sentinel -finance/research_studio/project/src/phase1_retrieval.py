"""Edge-friendly retriever initialization for Project Sentinel.

Utilities to initialize a Qdrant-backed vector store from a set of documents
or from files in data/raw_pdfs.
"""
from typing import List, Optional
from pathlib import Path

try:
    from langchain_community.document_loaders import TextLoader
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_qdrant import QdrantVectorStore
    from qdrant_client import QdrantClient
except Exception:
    TextLoader = None

from .config import VECTOR_DB, EMBEDDING_MODEL


def _load_texts_from_folder(folder: Path) -> List[str]:
    texts = []
    for p in folder.glob("**/*"):
        if p.is_file() and p.suffix.lower() in [".txt", ".pdf"]:
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    texts.append(f.read())
            except Exception:
                pass
    return texts


def initialize_edge_memory(documents: Optional[List[str]] = None, db_path: Optional[str] = None, collection_name: str = "financial_core"):
    """Create a QdrantVectorStore with provided documents.

    If documents is None, loads files from data/raw_pdfs.
    db_path defaults to `src/config.py` VECTOR_DB.
    """
    if db_path is None:
        db_path = str(VECTOR_DB)

    if documents is None:
        data_dir = Path(__file__).resolve().parents[1] / "data" / "raw_pdfs"
        documents = _load_texts_from_folder(data_dir)

    embeddings = None
    client = None
    vectorstore = None

    if TextLoader is None:
        raise ImportError("langchain_community and qdrant packages are required for retrieval; please install them.")

    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    client = QdrantClient(path=db_path)

    # Build simple doc-objects expected by langchain
    docs = []
    for i, t in enumerate(documents):
        docs.append(type('D', (), {'page_content': t, 'metadata': {'id': i}})())

    vectorstore = QdrantVectorStore.from_documents(docs, embeddings, collection_name=collection_name, client=client)
    return vectorstore.as_retriever(search_kwargs={"k": 3})
