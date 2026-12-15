"""
Automated classification scoring
Challenge ID: LLM-RC-002
"""

import json
from pathlib import Path


SCENARIOS = ("Part A", "Part B", "Part C")

VALID_LABELS = {
    "TRUE", "FALSE", "UNKNOWN"
}


def load_json(filename):

    with open(filename, encoding="utf-8") as file:
        return json.load(file)


def evaluate_answers(expected, submitted):

    correct = 0
    total = 0
    errors = []

    for scenario in SCENARIOS:

        expected_answers = expected[
            scenario
        ]["classifications"]

        submitted_answers = submitted.get(
            scenario, {}
        )

        for question, expected_value in (
            expected_answers.items()
        ):

            total += 1

            actual_value = str(
                submitted_answers.get(
                    question, "MISSING"
                )
            ).strip().upper()

            if (
                actual_value in VALID_LABELS
                and actual_value == expected_value
            ):

                correct += 1

            else:

                errors.append({
                    "scenario": scenario,
                    "question": question,
                    "expected": expected_value,
                    "actual": actual_value
                })

    accuracy = correct / total if total else 0

    return {
        "correct": correct,
        "total": total,
        "accuracy_percentage": round(
            accuracy * 100, 2
        ),
        "classification_score": round(
            accuracy * 60, 2
        ),
        "errors": errors
    }


def main():

    expected = load_json(
        "validation_results.json"
    )

    submitted = load_json(
        "amazon_ergo_answers.json"
    )

    result = evaluate_answers(
        expected, submitted
    )

    print("\nLLM-RC-002 Evaluation")
    print("=" * 50)

    print(
        "Correct:",
        result["correct"],
        "/",
        result["total"]
    )

    print(
        "Accuracy:",
        result["accuracy_percentage"],
        "%"
    )

    print(
        "Classification score:",
        result["classification_score"],
        "/ 60"
    )

    print("\nIncorrect or missing answers:")

    for error in result["errors"]:

        print(
            error["scenario"],
            error["question"],
            "Expected:", error["expected"],
            "Actual:", error["actual"]
        )

    Path("amazon_ergo_score.json").write_text(
        json.dumps(result, indent=4),
        encoding="utf-8"
    )


if __name__ == "__main__":
    main()


