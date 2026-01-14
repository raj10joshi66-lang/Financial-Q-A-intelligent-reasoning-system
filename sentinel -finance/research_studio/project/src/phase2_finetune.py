"""PEFT/LoRA helpers for financial reasoning alignment.

Provides small convenience wrappers used in training scripts.
"""

try:
    from unsloth import FastLanguageModel
except Exception:
    FastLanguageModel = None


def apply_peft_alignment(model, r: int = 16, target_modules=None, lora_alpha: int = 16, lora_dropout: float = 0.0):
    """Apply LoRA-style PEFT to a model. Returns the wrapped model.

    If `FastLanguageModel` is unavailable, raises ImportError.
    """
    if FastLanguageModel is None:
        raise ImportError("unsloth is required for apply_peft_alignment; install it or use an alternative PEFT API.")

    if target_modules is None:
        target_modules = ["q_proj", "k_proj", "v_proj", "o_proj"]

    return FastLanguageModel.get_peft_model(
        model,
        r=r,
        target_modules=target_modules,
        lora_alpha=lora_alpha,
        lora_dropout=lora_dropout,
    )
