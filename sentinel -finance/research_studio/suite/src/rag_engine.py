"""Qdrant-based offline memory engine for Sentinel Research Suite."""
from langchain_qdrant import QdrantVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from qdrant_client import QdrantClient

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .config import EMBED_MODEL


def setup_vector_db(data_dir: str = "data/synthetic_reports"):
    print("Initializing Offline Qdrant Memory...")
    loader = DirectoryLoader(data_dir, glob="*.txt", loader_cls=TextLoader)
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    splits = splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    QdrantVectorStore.from_documents(
        splits,
        embeddings,
        path="data/vectordb",
        collection_name="sentinel_financial_memory",
        force_recreate=True
    )
    print("✅ Knowledge Base Indexed.")


def get_retriever():
    client = QdrantClient(path="data/vectordb")
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    # Create a light-weight vectorstore wrapper
    vectorstore = QdrantVectorStore(client=client, collection_name="sentinel_financial_memory", embedding=embeddings)
    return vectorstore.as_retriever(search_kwargs={"k": 3})
