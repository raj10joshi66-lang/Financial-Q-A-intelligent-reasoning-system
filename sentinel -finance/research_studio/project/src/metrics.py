"""Research metrics for Project Sentinel.

Provides lightweight implementations for:
- faithfulness_score (overlap with retrieved docs)
- numerical_accuracy (compare numeric values against ground truth)
- measure_tps (tokens per second measurement for generation pipeline)
- memory_footprint (GPU/CPU memory usage measurement)
- traceability_score (fraction of reasoning steps tied to sources)

These are small research utilities suitable for local benchmarking.
"""
from collections import Counter
import re
import time
from typing import List, Tuple

try:
    import torch
except Exception:
    torch = None

try:
    import psutil
except Exception:
    psutil = None


NUM_REGEX = re.compile(r"[-+]?[0-9]*\.?[0-9]+(?:e[-+]?[0-9]+)?")


def _tokenize(text: str) -> List[str]:
    return re.findall(r"\w+", text.lower())


def faithfulness_score(answer: str, retrieved_docs: List[str]) -> float:
    """Compute a simple faithfulness score as the fraction of answer tokens
    that appear in the retrieved documents.

    Returns value in [0,1].
    """
    ans_tokens = _tokenize(answer)
    if not ans_tokens:
        return 0.0
    corpus = " \n ".join(retrieved_docs).lower()
    present = sum(1 for t in ans_tokens if t in corpus)
    return present / len(ans_tokens)


def extract_numbers(text: str) -> List[float]:
    found = NUM_REGEX.findall(text)
    nums = []
    for f in found:
        try:
            nums.append(float(f))
        except Exception:
            pass
    return nums


def numerical_accuracy(pred: str, gold: str, tol: float = 1e-2) -> Tuple[float, List[Tuple[float, float]]]:
    """Compare numeric mentions in pred vs gold.

    Simple metric: pair numbers by order and compute mean relative error.
    Returns (score, list of (pred, gold) pairs).
    If no numbers are found in gold, returns (1.0, []).
    """
    p_nums = extract_numbers(pred)
    g_nums = extract_numbers(gold)
    if not g_nums:
        return 1.0, []
    pairs = list(zip(p_nums, g_nums))
    if not pairs:
        return 0.0, []
    errors = []
    for p, g in pairs:
        if g == 0:
            rel = abs(p - g)
        else:
            rel = abs(p - g) / abs(g)
        errors.append(rel)
    mean_rel = sum(errors) / len(errors)
    score = max(0.0, 1.0 - mean_rel)  # 1.0 is perfect
    return score, pairs


def measure_tps(generate_fn, prompt: str, tokens_per_call: int = 128, iterations: int = 3) -> float:
    """Measure tokens-per-second for a generator function.

    generate_fn should be a callable that accepts a prompt and a max_new_tokens kwarg
    and returns text (or generated token length can be inferred).
    """
    total_tokens = 0
    start = time.time()
    for _ in range(iterations):
        out = generate_fn(prompt, max_new_tokens=tokens_per_call)
        # Attempt to infer tokens from output
        if isinstance(out, str):
            total_tokens += len(_tokenize(out))
        else:
            try:
                # HF Pipeline may return list of dicts
                if isinstance(out, list) and out and isinstance(out[0], dict):
                    txt = out[0].get("generated_text", "")
                    total_tokens += len(_tokenize(txt))
                else:
                    total_tokens += tokens_per_call
            except Exception:
                total_tokens += tokens_per_call
    elapsed = time.time() - start
    if elapsed == 0:
        return float("inf")
    return total_tokens / elapsed


def memory_footprint() -> dict:
    """Return a small memory footprint report.

    Includes GPU memory if cuda is available, plus system RAM usage.
    """
    report = {}
    if torch is not None and torch.cuda.is_available():
        report["gpu_allocated_bytes"] = torch.cuda.memory_allocated()
        report["gpu_reserved_bytes"] = torch.cuda.memory_reserved()
        report["gpu_device_count"] = torch.cuda.device_count()
    if psutil is not None:
        vm = psutil.virtual_memory()
        report["system_total_bytes"] = vm.total
        report["system_available_bytes"] = vm.available
    return report


def traceability_score(reasoning_steps: List[str], retrieved_docs: List[str]) -> float:
    """Compute traceability as fraction of reasoning steps that contain substrings
    from any retrieved document (simple heuristic).
    """
    if not reasoning_steps:
        return 0.0
    doc_text = "\n".join(retrieved_docs).lower()
    linked = 0
    for s in reasoning_steps:
        s_tokens = _tokenize(s)
        if not s_tokens:
            continue
        # if at least one token appears in doc, count as linked
        if any(t in doc_text for t in s_tokens[:8]):
            linked += 1
    return linked / len(reasoning_steps)
