import json
from pathlib import Path

dataset_dir = Path(__file__).resolve().parents[1] / "datasets"

draft_path = dataset_dir / "interview_answers_draft.json"
reviewed_path = dataset_dir / "interview_answers_reviewed.json"

source = reviewed_path if reviewed_path.exists() else draft_path

with open(source, encoding="utf-8") as file:
    dataset = json.load(file)

criteria = {
    "correctness": 4,
    "depth": 3,
    "clarity": 2,
    "practical": 1,
}

for sample in dataset:

    if sample["reviewed"]:
        continue

    print("\n" + "=" * 60)
    print("ID:", sample["id"])
    print("Question:", sample["question"])
    print("Reference:", sample["reference_answer"])
    print("Answer:", sample["candidate_answer"])

    print("\nProposed scores:", sample["proposed_scores"])

    choice = input(
        "\n[a] Accept | [e] Edit | [s] Skip | [q] Quit: "
    ).strip().lower()

    if choice == "q":
        break

    if choice == "a":
        sample["human_scores"] = sample["proposed_scores"].copy()

    elif choice == "e":
        scores = {}

        for criterion, maximum in criteria.items():
            while True:
                value = input(f"{criterion} (0-{maximum}): ")

                if value.isdigit() and 0 <= int(value) <= maximum:
                    scores[criterion] = int(value)
                    break

                print("Invalid score. Try again.")

        sample["human_scores"] = scores

    else:
        continue

    sample["reviewed"] = True

    with open(reviewed_path, "w", encoding="utf-8") as file:
        json.dump(dataset, file, indent=4)

    print("Annotation saved.")

reviewed_count = sum(
    sample["reviewed"] for sample in dataset
)

print(f"\nReviewed: {reviewed_count}/{len(dataset)}")