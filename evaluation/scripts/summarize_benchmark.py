import csv
import json
from pathlib import Path
from statistics import mean

from load_dataset import load_dataset

from metrics import (
    calculate_mae,
    calculate_spearman,
    calculate_latency,
    calculate_failure_rate,
)

results_dir = Path(__file__).resolve().parents[1] / "results"

checkpoint_path = results_dir / "benchmark_checkpoint.json"

results = json.loads(
    checkpoint_path.read_text(encoding="utf-8")
)

samples = load_dataset(split="heldout")

sample_ids = {sample["id"] for sample in samples}

evaluators = ["baseline", "rubric", "grounded"]

rows = [
    row for row in results.values()
    if row["sample_id"] in sample_ids
]

successful_ids = {}

for name in evaluators:

    successful_ids[name] = {
        row["sample_id"]
        for row in rows
        if row["evaluator"] == name
        and row["status"] == "success"
    }

common_ids = set.intersection(
    *successful_ids.values()
)

print("Held-out samples:", len(samples))
print("Common successful samples:", len(common_ids))


def summarize(name, selected_rows, expected_count):

    successful = [
        row for row in selected_rows
        if row["status"] == "success"
    ]

    actual = [
        row["human_score"] for row in successful
    ]

    predicted = [
        row["ai_score"] for row in successful
    ]

    latencies = [
        row["latency_ms"] for row in successful
    ]

    tokens = [
        row["total_tokens"]
        for row in successful
        if row["total_tokens"] is not None
    ]

    return {
        "evaluator": name,
        "expected_samples": expected_count,
        "attempted_samples": len(selected_rows),
        "successful_samples": len(successful),

        "mae": (
            calculate_mae(actual, predicted)
            if successful else None
        ),

        "spearman": calculate_spearman(
            actual, predicted
        ),

        "latency": calculate_latency(latencies),

        "failure_rate": (
            calculate_failure_rate(
                len(selected_rows),
                len(successful),
            )
            if selected_rows else None
        ),

        "average_tokens": (
            round(mean(tokens), 2)
            if tokens else None
        ),
    }


report = {
    "heldout_samples": len(samples),
    "common_samples": len(common_ids),
    "individual_metrics": [],
    "common_sample_metrics": [],
}


for name in evaluators:

    evaluator_rows = [
        row for row in rows
        if row["evaluator"] == name
    ]

    report["individual_metrics"].append(
        summarize(
            name,
            evaluator_rows,
            len(samples),
        )
    )

    common_rows = [
        row for row in evaluator_rows
        if row["sample_id"] in common_ids
    ]

    report["common_sample_metrics"].append(
        summarize(
            name,
            common_rows,
            len(common_ids),
        )
    )


output_path = results_dir / "benchmark_summary.json"

output_path.write_text(
    json.dumps(report, indent=4),
    encoding="utf-8",
)

csv_path = results_dir / "benchmark_results.csv"

if rows:
    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys(),
        )

        writer.writeheader()
        writer.writerows(rows)


print(json.dumps(report, indent=4))
print(f"\nReport saved: {output_path}")