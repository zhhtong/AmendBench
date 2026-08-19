"""Run the synthetic two-reviewer validation exercise.

This script deliberately labels its output as simulated. It is a workflow and
statistics smoke test, not a substitute for independent expert annotation.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "validation_simulated"


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def kappa(values_a: list[str], values_b: list[str]) -> float:
    n = len(values_a)
    observed = sum(a == b for a, b in zip(values_a, values_b)) / n
    labels = sorted(set(values_a) | set(values_b))
    expected = sum(values_a.count(label) * values_b.count(label) for label in labels) / (n * n)
    return 1.0 if expected == 1.0 and observed == 1.0 else (observed - expected) / (1 - expected)


def main() -> None:
    a = {row["case_id"]: row for row in read_jsonl(DATA / "reviewer_clinops.jsonl")}
    b = {row["case_id"]: row for row in read_jsonl(DATA / "reviewer_regulatory_safety.jsonl")}
    adjudicated = {row["case_id"]: row for row in read_jsonl(DATA / "adjudicated.jsonl")}
    cases = sorted(a)
    print("SIMULATED_VALIDATION_ONLY=true")
    print(f"case_count={len(cases)}")
    print(f"severity_kappa={kappa([a[c]['severity'] for c in cases], [b[c]['severity'] for c in cases]):.3f}")
    print(f"escalation_kappa={kappa([str(a[c]['escalation']) for c in cases], [str(b[c]['escalation']) for c in cases]):.3f}")
    exact_category = sum(a[c]["category"] == b[c]["category"] for c in cases) / len(cases)
    print(f"category_agreement={exact_category:.3f}")
    print(f"adjudicated_cases={len(adjudicated)}")
    print("interpretation=role-play annotations are not human ground truth or clinical evidence")


if __name__ == "__main__":
    main()
