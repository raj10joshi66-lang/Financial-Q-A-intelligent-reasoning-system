"""PEFT/LoRA training script (simplified for research workflow).

This is a lightweight wrapper; adapt it to your infra (unsloth/trl) for faster runs.
"""
try:
    from unsloth import FastLanguageModel
    from datasets import load_dataset
    from trl import SFTTrainer
    from transformers import TrainingArguments
except Exception:
    FastLanguageModel = None

from .config import TRAIN_PATH


def train_adapter(quick: bool = True):
    if FastLanguageModel is None:
        raise ImportError('unsloth/trl not available in this environment')

    print('Starting LoRA fine-tuning (research quick-run)...')
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name='unsloth/Qwen2.5-3B-Instruct',
        max_seq_length=2048,
        dtype=None,
        load_in_4bit=True,
    )

    model = FastLanguageModel.get_peft_model(model, r=16, target_modules=['q_proj','k_proj','v_proj','o_proj'])
    dataset = load_dataset('json', data_files=str(TRAIN_PATH), split='train')

    trainer = SFTTrainer(model=model, tokenizer=tokenizer, train_dataset=dataset, dataset_text_field='output', max_seq_length=1024,
                         args=TrainingArguments(per_device_train_batch_size=1, max_steps=10, learning_rate=2e-4, output_dir='models/sentinel_adapter'))
    trainer.train()
    model.save_pretrained('models/sentinel_adapter')
    tokenizer.save_pretrained('models/sentinel_adapter')
    print('✅ Adapter trained and saved to models/sentinel_adapter')


if __name__ == '__main__':
    train_adapter()
