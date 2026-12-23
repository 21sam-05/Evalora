import csv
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


samples = load_dataset()[:10]

evaluators = {
    "baseline": evaluate_baseline,
    "rubric": evaluate_rubric,
    "grounded": evaluate_grounded,
}

results = []

for sample in samples:

    print(f"\nEvaluating: {sample['id']}")

    for name, evaluator in evaluators.items():

        row = {
            "sample_id": sample["id"],
            "evaluator": name,
            "human_score": sample["human_total"],
            "ai_score": None,
            "absolute_error": None,
            "latency_ms": None,
            "status": "failed",
        }

        try:
            args = [
                sample["question"],
                sample["candidate_answer"],
            ]

            if name == "grounded":
                args.append(sample["reference_answer"])

            result = evaluator(*args)

            score = result.data.score

            row.update({
                "ai_score": score,
                "absolute_error": abs(
                    sample["human_total"] - score
                ),
                "latency_ms": result.metadata.latency_ms,
                "status": "success",
            })

            print(f"{name}: {score}/10")

        except LLMError as exc:
            print(f"{name} failed: {exc}")

        results.append(row)

output_path = (
    Path(__file__).resolve().parents[1]
    / "results"
    / "day05_pilot.csv"
)

output_path.parent.mkdir(
    parents=True,
    exist_ok=True,
)

if not results:
    raise ValueError("No reviewed samples available.")

with open(output_path, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys(),
    )

    writer.writeheader()
    writer.writerows(results)


print("\n--- PILOT RESULTS ---")

for name in evaluators:

    successful = [
        row for row in results
        if row["evaluator"] == name
        and row["status"] == "success"
    ]

    if not successful:
        print(f"{name}: All evaluations failed")
        continue

    mae = sum(
        row["absolute_error"]
        for row in successful
    ) / len(successful)

    avg_latency = sum(
        row["latency_ms"]
        for row in successful
    ) / len(successful)

    failure_rate = (
        1 - len(successful) / len(samples)
    ) * 100

    print(f"\n{name.upper()}")
    print(f"MAE: {mae:.2f}")
    print(f"Average latency: {avg_latency:.2f} ms")
    print(f"Failure rate: {failure_rate:.2f}%")

print(f"\nResults saved to: {output_path}")
