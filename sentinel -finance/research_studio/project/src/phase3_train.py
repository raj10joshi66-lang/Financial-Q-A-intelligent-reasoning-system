from unsloth import FastLanguageModel
from datasets import load_dataset
from trl import SFTTrainer
from transformers import TrainingArguments
from .config import TUNING_DATA_PATH


def train_sentinel():
    print("🚀 Phase 3: Starting LoRA Fine-Tuning...")

    # 1. Load Model (Optimized for Unsloth)
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name = "unsloth/Qwen1.5-1.8B-Chat",
        max_seq_length = 2048,
        dtype = None,
        load_in_4bit = True,
    )

    # 2. Add LoRA Adapters
    model = FastLanguageModel.get_peft_model(
        model,
        r = 16,
        target_modules = ["q_proj", "k_proj", "v_proj", "o_proj"],
        lora_alpha = 16,
        lora_dropout = 0,
        bias = "none",
        use_gradient_checkpointing = "unsloth",
    )

    # 3. Load Data
    dataset = load_dataset("json", data_files=str(TUNING_DATA_PATH), split="train")

    # 4. Trainer
    trainer = SFTTrainer(
        model = model,
        tokenizer = tokenizer,
        train_dataset = dataset,
        dataset_text_field = "output",
        max_seq_length = 2048,
        args = TrainingArguments(
            per_device_train_batch_size = 2,
            gradient_accumulation_steps = 4,
            max_steps = 30, # Quick run for demo
            learning_rate = 2e-4,
            fp16 = True,
            logging_steps = 1,
            output_dir = "models/sentinel_lora",
        ),
    )

    trainer.train()

    # 5. Save for Inference
    model.save_pretrained("models/sentinel_lora_final")
    tokenizer.save_pretrained("models/sentinel_lora_final")
    print("✅ Sentinel Model Fine-Tuned and Saved!")


if __name__ == "__main__":
    train_sentinel()
