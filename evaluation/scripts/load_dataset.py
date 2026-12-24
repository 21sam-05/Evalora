import json
from pathlib import Path


def load_dataset(split=None):
    path = (
        Path(__file__).resolve().parents[1]
        / "datasets"
        / "interview_answers_reviewed.json"
    )

    with open(path, encoding="utf-8") as file:
        dataset = json.load(file)

    reviewed = [
        sample for sample in dataset
        if sample["reviewed"]
    ]

    criteria = {
        "correctness": 4,
        "depth": 3,
        "clarity": 2,
        "practical": 1,
    }

    development_questions = (
        "DBMS_001_",
        "PY_001_",
    )

    seen_ids = set()

    for sample in reviewed:
        if sample["id"] in seen_ids:
            raise ValueError("Duplicate sample ID")

        seen_ids.add(sample["id"])

        scores = sample["human_scores"]

        if not isinstance(scores, dict):
            raise ValueError("Missing human scores")

        if set(scores) != set(criteria):
            raise ValueError("Invalid scoring criteria")

        for criterion, maximum in criteria.items():
            score = scores[criterion]

            if type(score) is not int or not 0 <= score <= maximum:
                raise ValueError(
                    f"Invalid score: {sample['id']} - {criterion}"
                )

        sample["human_total"] = sum(scores.values())

        sample["split"] = (
            "development"
            if sample["id"].startswith(development_questions)
            else "heldout"
        )

    if split is not None:
        return [
            sample for sample in reviewed
            if sample["split"] == split
        ]

    return reviewed


if __name__ == "__main__":

    samples = load_dataset()
    development = load_dataset("development")
    heldout = load_dataset("heldout")

    print("Total reviewed:", len(samples))
    print("Development:", len(development))
    print("Held-out:", len(heldout))