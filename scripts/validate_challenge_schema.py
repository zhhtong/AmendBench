"""Validate the synthetic robustness challenge schema without scoring clinical claims."""
import json
from pathlib import Path

REQUIRED = {"id", "failure_mode", "v1", "v2", "expected", "escalation"}
PATH = Path(__file__).resolve().parents[1] / "data" / "challenges" / "amendbench_challenge_v0.jsonl"


def main() -> None:
    rows = [json.loads(line) for line in PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = [row["id"] for row in rows]
    assert len(rows) == 8 and len(set(ids)) == len(ids)
    assert all(REQUIRED <= row.keys() for row in rows)
    assert all(row["escalation"] for row in rows[1:])
    print(f"challenge_cases={len(rows)}")
    print("synthetic_targets_only=true")


if __name__ == "__main__":
    main()
