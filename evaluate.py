from __future__ import annotations

from baseline import run_baseline
from quote_analyzer import run_local_recommendation
from sample_cases import SAMPLE_CASES


def _is_correct(actual: str, expected: str) -> bool:
    if expected == "Needs review":
        return actual in {"Unable to determine", "Needs review"}
    return actual == expected


def main() -> None:
    rows = []
    baseline_correct = 0
    proposed_correct = 0

    for case in SAMPLE_CASES:
        baseline = run_baseline(case["quotes"])
        proposed = run_local_recommendation(case["quotes"], case["priority"])

        baseline_ok = _is_correct(baseline["recommended_supplier"], case["expected_supplier"])
        proposed_ok = _is_correct(proposed["recommended_supplier"], case["expected_supplier"])
        baseline_correct += int(baseline_ok)
        proposed_correct += int(proposed_ok)

        rows.append(
            {
                "case_id": case["case_id"],
                "priority": case["priority"],
                "expected": case["expected_supplier"],
                "baseline": baseline["recommended_supplier"],
                "baseline_ok": baseline_ok,
                "proposed": proposed["recommended_supplier"],
                "proposed_ok": proposed_ok,
            }
        )

    print("# Evaluation Results")
    print()
    print(f"Baseline correct: {baseline_correct}/{len(SAMPLE_CASES)}")
    print(f"Proposed correct: {proposed_correct}/{len(SAMPLE_CASES)}")
    print()
    print("| Case | Priority | Expected | Baseline | Proposed |")
    print("| --- | --- | --- | --- | --- |")
    for row in rows:
        baseline_mark = "OK" if row["baseline_ok"] else "MISS"
        proposed_mark = "OK" if row["proposed_ok"] else "MISS"
        print(
            f"| {row['case_id']} | {row['priority']} | {row['expected']} | "
            f"{row['baseline']} ({baseline_mark}) | {row['proposed']} ({proposed_mark}) |"
        )


if __name__ == "__main__":
    main()
