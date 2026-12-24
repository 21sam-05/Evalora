import json
import os
import sys
from pathlib import Path

import django

sys.path.insert(0, "/app")

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings",
)

django.setup()

from load_dataset import load_dataset

from apps.evaluator.services import (
    evaluate_baseline,
    evaluate_rubric,
    evaluate_grounded,
)

from apps.common.llm.exceptions import LLMError


evaluators = {
    "baseline": evaluate_baseline,
    "rubric": evaluate_rubric,
    "grounded": evaluate_grounded,
}

samples = load_dataset(split="heldout")

if not samples:
    raise ValueError("No reviewed held-out samples.")

results_dir = Path(__file__).resolve().parents[1] / "results"

results_dir.mkdir(parents=True, exist_ok=True)

checkpoint_path = results_dir / "benchmark_checkpoint.json"

if checkpoint_path.exists():
    results = json.loads(
        checkpoint_path.read_text(encoding="utf-8")
    )
else:
    results = {}


def save_checkpoint():
    temp_path = checkpoint_path.with_suffix(".tmp")

    temp_path.write_text(
        json.dumps(results, indent=4),
        encoding="utf-8",
    )

    temp_path.replace(checkpoint_path)


for sample in samples:
    for name, evaluator in evaluators.items():

        key = f"{sample['id']}:{name}"

        previous = results.get(key, {})

        if previous.get("status") == "success":
            print(f"Skipping {key}")
            continue

        row = {
            "sample_id": sample["id"],
            "topic": sample["topic"],
            "evaluator": name,
            "human_score": sample["human_total"],
            "ai_score": None,
            "latency_ms": None,
            "total_tokens": None,
            "attempts": None,
            "status": "failed",
            "error": None,
        }

        try:
            args = [
                sample["question"],
                sample["candidate_answer"],
            ]

            if name == "grounded":
                args.append(sample["reference_answer"])

            result = evaluator(*args)

            row.update({
                "ai_score": result.data.score,
                "latency_ms": result.metadata.latency_ms,
                "total_tokens": (
                    result.metadata.usage.total_tokens
                ),
                "attempts": result.metadata.attempts,
                "status": "success",
            })

            print(f"{key}: {row['ai_score']}/10")

        except LLMError as exc:
            row["error"] = str(exc)
            print(f"{key}: FAILED - {exc}")

        results[key] = row

        save_checkpoint()


print("\nBenchmark execution completed.")
print(f"Checkpoint: {checkpoint_path}")