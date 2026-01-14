"""Evaluation harness for Project Sentinel.

Supports running simple benchmarks over a dataset of (instruction,input,output)
entries (e.g., `data/tuning_dataset.jsonl`) and computes metrics defined in
`src/metrics.py`.
"""
import json
from pathlib import Path
from typing import List

from .metrics import faithfulness_score, numerical_accuracy, measure_tps
from .phase3_app import run_experiment


def _load_jsonl(path: Path) -> List[dict]:
    arr = []
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            arr.append(json.loads(line))
    return arr


def evaluate_on_dataset(dataset_path: Path, llm_callable, retriever=None, max_examples: int = 20):
    data = _load_jsonl(dataset_path)
    results = []
    for i, ex in enumerate(data[:max_examples]):
        query = ex.get('instruction') + " " + ex.get('input', '')
        gold = ex.get('output', '')
        res = run_experiment(query, llm_callable, retriever=retriever)
        analysis = res.get('analysis', '')
        context = res.get('context', [])

        faith = faithfulness_score(analysis, context)
        num_score, pairs = numerical_accuracy(analysis, gold)

        results.append({
            'idx': i,
            'query': query,
            'gold': gold,
            'analysis': analysis,
            'faithfulness': faith,
            'numerical_score': num_score,
            'pairs': pairs,
            'traceability': res.get('traceability', 0.0)
        })

    # Aggregate
    avg_faith = sum(r['faithfulness'] for r in results) / len(results) if results else 0
    avg_num = sum(r['numerical_score'] for r in results) / len(results) if results else 0
    avg_trace = sum(r['traceability'] for r in results) / len(results) if results else 0

    report = {
        'examples': len(results),
        'avg_faithfulness': avg_faith,
        'avg_numerical_accuracy': avg_num,
        'avg_traceability': avg_trace,
        'details': results
    }
    return report


if __name__ == '__main__':
    print('Run using an interactive session or import evaluate.evaluate_on_dataset')
