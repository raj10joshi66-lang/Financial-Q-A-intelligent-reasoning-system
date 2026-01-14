import os
from qdrant_client import QdrantClient, models
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from .config import QDRANT_URL

COLLECTION_NAME = "sentinel_finance_bq"
EMBED_MODEL = "mixedbread-ai/mxbai-embed-large-v1"


def create_quantized_index(raw_data_path: str = "./data/raw_10k"):
    client = QdrantClient(url=QDRANT_URL)

    if not client.collection_exists(COLLECTION_NAME):
        print(f"📉 Creating Binary Quantized Collection: {COLLECTION_NAME}")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=1024,
                distance=models.Distance.COSINE
            ),
            quantization_config=models.BinaryQuantization(
                binary=models.BinaryQuantizationConfig(
                    always_ram=True
                )
            )
        )

    print("📂 Loading dataset (this may take time)...")
    loader = DirectoryLoader(raw_data_path, glob="**/*.pdf", loader_cls=PyPDFLoader)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
    splits = splitter.split_documents(docs)

    print(f"🧩 Indexing {len(splits)} chunks...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    QdrantVectorStore.from_documents(
        splits,
        embeddings,
        url=QDRANT_URL,
        collection_name=COLLECTION_NAME
    )
    print("✅ Indexing Complete. 10GB Data compressed to ~300MB-2GB in Qdrant.")


if __name__ == "__main__":
    create_quantized_index()
