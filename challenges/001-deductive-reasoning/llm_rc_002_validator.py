"""
Ultimate LLM Reasoning Challenge 2027
Challenge ID: LLM-RC-002

Multi-Level Deductive Reasoning Validator

Method:
Exhaustive Boolean model enumeration
"""

from itertools import product
from time import perf_counter
import json
import csv


VARIABLES = tuple("ABCDEFGHIJKLMNOPQR")

BASE_FACTS = {
    "A": True,
    "L": True,
    "N": True,
    "Q": False,
    "R": False
}


# Each rule consists of:
# (antecedent variables, consequent variable)

RULES = [
    (("A",), "C"),
    (("C",), "D"),
    (("D",), "E"),
    (("E", "L"), "F"),
    (("F",), "G"),
    (("G",), "H"),
    (("E",), "I"),
    (("I",), "J"),
    (("J",), "K"),
    (("L",), "M"),
    (("M", "N"), "O"),
    (("P",), "B"),
    (("Q",), "B"),
    (("B",), "C"),
    (("B",), "R"),
    (("P",), "E"),
    (("Q",), "L"),
    (("R",), "K"),
    (("F", "N"), "O"),
    (("B", "L"), "M")
]


QUESTIONS = {
    "Q01": "B",
    "Q02": "C",
    "Q03": "D",
    "Q04": "E",
    "Q05": "F",
    "Q06": "G",
    "Q07": "H",
    "Q08": "I",
    "Q09": "J",
    "Q10": "K",
    "Q11": "M",
    "Q12": "O",
    "Q13": "P",
    "Q14": "Q",
    "Q15": "R"
}


def satisfies_facts(assignment, facts):
    """Check all established facts."""

    return all(
        assignment[variable] == value
        for variable, value in facts.items()
    )


def satisfies_rules(assignment):
    """Check all material implications."""

    for antecedents, consequent in RULES:

        antecedent_true = all(
            assignment[variable]
            for variable in antecedents
        )

        consequent_true = assignment[consequent]

        if antecedent_true and not consequent_true:
            return False

    return True


def enumerate_valid_models(facts):
    """Find every logically valid interpretation."""

    valid_models = []
    evaluated = 0

    for values in product(
        (False, True),
        repeat=len(VARIABLES)
    ):

        assignment = dict(zip(VARIABLES, values))

        evaluated += 1

        if not satisfies_facts(assignment, facts):
            continue

        if not satisfies_rules(assignment):
            continue

        valid_models.append(assignment)

    return valid_models, evaluated


def classify_statement(variable, models):
    """Classify a variable using all valid models."""

    if not models:
        return "INCONSISTENT"

    values = {
        model[variable]
        for model in models
    }

    if values == {True}:
        return "TRUE"

    if values == {False}:
        return "FALSE"

    return "UNKNOWN"


def evaluate_scenario(name, facts):
    """Execute one benchmark scenario."""

    start = perf_counter()

    models, evaluated = enumerate_valid_models(facts)

    elapsed = perf_counter() - start

    classifications = {}

    for question_id, variable in QUESTIONS.items():

        classifications[question_id] = (
            classify_statement(variable, models)
        )

    return {
        "scenario": name,
        "facts": facts,
        "candidate_assignments": evaluated,
        "valid_models": len(models),
        "consistent": bool(models),
        "execution_time_seconds": elapsed,
        "classifications": classifications
    }


def create_scenarios():
    """Create three independent scenarios."""

    scenario_a = BASE_FACTS.copy()

    scenario_b = BASE_FACTS.copy()
    scenario_b.pop("R")

    scenario_c = BASE_FACTS.copy()
    scenario_c.pop("L")
    scenario_c.pop("N")

    return {
        "Part A": scenario_a,
        "Part B": scenario_b,
        "Part C": scenario_c
    }


def export_json(results):
    """Export machine-readable validation results."""

    with open(
        "validation_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(results, file, indent=4)


def export_csv(results):
    """Export classifications to CSV."""

    with open(
        "expected_classifications.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Question",
            "Variable",
            "Part A",
            "Part B",
            "Part C"
        ])

        for question_id, variable in QUESTIONS.items():

            writer.writerow([
                question_id,
                variable,
                results["Part A"]["classifications"][question_id],
                results["Part B"]["classifications"][question_id],
                results["Part C"]["classifications"][question_id]
            ])


def print_results(results):
    """Display benchmark validation results."""

    print("\nLLM Reasoning Challenge 002")
    print("=" * 65)

    for name, result in results.items():

        print(f"\n{name}")

        print(
            "Candidate assignments:",
            result["candidate_assignments"]
        )

        print(
            "Valid interpretations:",
            result["valid_models"]
        )

        print("Consistent:", result["consistent"])

        print(
            "Execution time:",
            f'{result["execution_time_seconds"]:.6f}',
            "seconds"
        )

    print("\nExpected classifications")
    print("-" * 65)

    print(
        f"{'Question':<12}"
        f"{'Variable':<10}"
        f"{'Part A':<12}"
        f"{'Part B':<12}"
        f"{'Part C':<12}"
    )

    for question_id, variable in QUESTIONS.items():

        a = results["Part A"]["classifications"][question_id]
        b = results["Part B"]["classifications"][question_id]
        c = results["Part C"]["classifications"][question_id]

        print(
            f"{question_id:<12}"
            f"{variable:<10}"
            f"{a:<12}"
            f"{b:<12}"
            f"{c:<12}"
        )


def main():

    scenarios = create_scenarios()

    results = {
        name: evaluate_scenario(name, facts)
        for name, facts in scenarios.items()
    }

    # Verify the expected number of logical models.

    assert results["Part A"]["valid_models"] == 1
    assert results["Part B"]["valid_models"] == 4
    assert results["Part C"]["valid_models"] == 30

    assert all(
        result["consistent"]
        for result in results.values()
    )

    print_results(results)

    export_json(results)
    export_csv(results)

    print("\nResults exported successfully.")


if __name__ == "__main__":
    main()

