import json
import os
import sys
from pathlib import Path
from statistics import mean

import django

sys.path.insert(0,"/app")

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings",
)

django.setup()

from load_dataset import load_dataset
from metrics import calculate_consistency

from apps.evaluator.services import(
    evaluate_baseline,
    evaluate_rubric,
    evaluate_grounded,
)

from apps.common.llm.exceptions import LLMError

evaluators={
    "baseline": evaluate_baseline,
    "rubric":evaluate_rubric,
    "grounded": evaluate_grounded
}

samples =load_dataset(split="heldout")[:3]

REPEATS=3

results=[]

for sample in samples:

    for name, evaluator in evaluators.items():

        scores = []

        for attempt in range(REPEATS):

            try:
                args = [
                    sample["question"],
                    sample["candidate_answer"],
                ]

                if name == "grounded":
                    args.append(
                        sample["reference_answer"]
                    )

                result = evaluator(*args)

                scores.append(result.data.score)

            except LLMError as exc:
                print(f"Evaluation failed: {exc}")

        deviation = (
            calculate_consistency(scores)
            if len(scores) == REPEATS
            else None
        )

        row = {
            "sample_id": sample["id"],
            "evaluator": name,
            "scores": scores,
            "successful_runs": len(scores),
            "failed_runs": REPEATS - len(scores),
            "standard_deviation": deviation,
        }

        results.append(row)

        print(row)


summary = {}

for name in evaluators:

    deviations = [
        row["standard_deviation"]
        for row in results
        if row["evaluator"] == name
        and row["standard_deviation"] is not None
    ]

    summary[name] = {
        "complete_samples": len(deviations),
        "average_standard_deviation": (
            round(mean(deviations), 4)
            if deviations else None
        ),
    }


report = {
    "samples": len(samples),
    "repeats": REPEATS,
    "results": results,
    "summary": summary,
}

output_path = (
    Path(__file__).resolve().parents[1]
    / "results"
    / "consistency_results.json"
)

output_path.write_text(
    json.dumps(report, indent=4),
    encoding="utf-8",
)

print("\n--- CONSISTENCY SUMMARY ---")
print(json.dumps(summary, indent=4))