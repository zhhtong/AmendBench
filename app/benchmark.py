from __future__ import annotations

import json
from pathlib import Path

from app.assessment import assess_with_graph
from app.context import StudyContext
from app.evaluation import (
    evidence_completeness,
    score_escalations,
    score_findings,
    score_impact_routing,
)

BENCHMARK_PATH = Path(__file__).resolve().parent.parent / "data" / "benchmark" / "amendbench_v0.jsonl"


def run_benchmark(path: Path = BENCHMARK_PATH) -> dict[str, float | int]:
    """Run the synthetic benchmark and aggregate its risk-weighted finding metrics."""
    predicted = []
    predicted_edges = []
    gold = []
    predicted_escalations = []
    gold_escalations = []
    case_count = 0
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            case = json.loads(line)
            case_count += 1
            context = StudyContext(**case.get("study_context", {"jurisdiction": "global_demo", "study_phase": "phase_2"}))
            result = assess_with_graph(case["v1"], case["v2"], context)
            predicted.extend(result.findings)
            predicted_edges.extend(result.impact_graph.edges)
            predicted_escalations.extend(item.reason for item in result.escalations)
            gold_escalations.extend(case.get("gold_escalation_reasons", []))
            gold.extend(case["gold_findings"])
    return {
        "case_count": case_count,
        **score_findings(predicted, gold),
        **score_impact_routing(predicted_edges, gold),
        **evidence_completeness(predicted),
        **score_escalations(predicted_escalations, gold_escalations),
    }


if __name__ == "__main__":
    print(json.dumps(run_benchmark(), indent=2))
