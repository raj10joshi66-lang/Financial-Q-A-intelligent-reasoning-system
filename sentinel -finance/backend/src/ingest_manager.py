import os
import json
from qdrant_client import QdrantClient, models
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from .config import QDRANT_URL, COLLECTION_NAME, RAW_DATA_DIR, PROCESSED_DIR


def compress_data_for_mobile():
    print("🚀 Starting Offline Data Compression Pipeline...")

    # 1. Use a Local Embedding Model (Runs on your machine, not API)
    print("🧠 Loading Local Embedding Model (mxbai-embed-large-v1)...")
    embeddings_model = HuggingFaceEmbeddings(
        model_name="mixedbread-ai/mxbai-embed-large-v1",
        model_kwargs={"device": "cpu"}
    )

    # 2. Init Local Qdrant
    client = QdrantClient(url=QDRANT_URL)

    # 3. Define Binary Quantization (32x Compression)
    if not client.collection_exists(COLLECTION_NAME):
        print(f"⚙️ Creating Offline Collection: {COLLECTION_NAME}")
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

    # 4. Process PDFs Locally
    print("📂 Reading PDFs from local disk...")
    loader = DirectoryLoader(RAW_DATA_DIR, glob="**/*.pdf", loader_cls=PyPDFLoader)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=64)
    splits = splitter.split_documents(docs)

    print(f"🧩 Processing {len(splits)} chunks locally...")

    # 5. Generate Knowledge Pack for Android
    mobile_knowledge_pack = []

    for i, doc in enumerate(splits):
        mobile_knowledge_pack.append({
            "id": f"doc_{i}",
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown")
        })

    # 6. Save Artifacts
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    json_path = os.path.join(PROCESSED_DIR, "knowledge_pack_v1.json")

    with open(json_path, "w") as f:
        json.dump(mobile_knowledge_pack, f)

    print(f"✅ Offline Knowledge Pack created at: {json_path}")
    print("   (Ready for Android Download)")


if __name__ == "__main__":
    compress_data_for_mobile()
