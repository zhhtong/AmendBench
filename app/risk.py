from __future__ import annotations

from dataclasses import dataclass

RISK_SCORES = {"high": 85, "medium": 55, "low": 25}


@dataclass(frozen=True)
class RiskAssessment:
    score: int
    reasons: list[str]
    owners: list[str]
    requires_human_review: bool


def score_change(rule: dict, evidence_complete: bool = True) -> RiskAssessment:
    """Route a controlled-rule change without pretending to make a compliance decision."""
    score = RISK_SCORES[rule["risk"]]
    reasons = [rule["rationale"]]
    if not evidence_complete:
        score = min(100, score + 10)
        reasons.append("Evidence is incomplete; human review is required before routing.")
    return RiskAssessment(
        score=score,
        reasons=reasons,
        owners=rule.get("owners", []),
        requires_human_review=rule["risk"] == "high" or not evidence_complete,
    )
