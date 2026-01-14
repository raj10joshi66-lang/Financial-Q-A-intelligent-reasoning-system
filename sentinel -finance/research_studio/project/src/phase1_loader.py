from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
from pathlib import Path
from .config import BASE_MODEL

MODEL_ID = BASE_MODEL


def load_base_model():
    print(f"Loading {MODEL_ID}...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        device_map="auto",
        torch_dtype=torch.float16,
        trust_remote_code=True
    )
    return model, tokenizer


if __name__ == "__main__":
    model, tokenizer = load_base_model()
    print("✅ Phase 1 Complete: Qwen Model Loaded Successfully.")
