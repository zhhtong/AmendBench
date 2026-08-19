from __future__ import annotations

from app.models import Finding, ImpactEdge

RISK_WEIGHTS = {"high": 4, "medium": 2, "low": 1}


def score_findings(predicted: list[Finding], gold: list[dict]) -> dict[str, float | int]:
    predicted_categories = {finding.category.value for finding in predicted}
    gold_categories = {item["category"] for item in gold}
    true_positives = len(predicted_categories & gold_categories)
    false_positives = len(predicted_categories - gold_categories)
    total_weight = sum(RISK_WEIGHTS[item["risk"]] for item in gold)
    matched_weight = sum(
        RISK_WEIGHTS[item["risk"]] for item in gold if item["category"] in predicted_categories
    )
    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "weighted_recall": round(matched_weight / total_weight, 3) if total_weight else 1.0,
    }


def score_impact_routing(predicted: list[ImpactEdge], gold: list[dict]) -> dict[str, float | int]:
    """Score whether changes are routed to the correct artefact, role, and action."""
    predicted_packages = {
        (edge.artefact, edge.owner_role, edge.required_action)
        for edge in predicted
    }
    gold_packages = [
        (item["risk"], package)
        for item in gold
        for package in item.get("work_packages", [])
    ]
    gold_keys = {
        (package["artefact"], package["owner_role"], package["required_action"])
        for _, package in gold_packages
    }
    matched_weight = sum(
        RISK_WEIGHTS[risk]
        for risk, package in gold_packages
        if (package["artefact"], package["owner_role"], package["required_action"]) in predicted_packages
    )
    total_weight = sum(RISK_WEIGHTS[risk] for risk, _ in gold_packages)
    return {
        "impact_true_positives": len(predicted_packages & gold_keys),
        "impact_false_positives": len(predicted_packages - gold_keys),
        "impact_weighted_recall": round(matched_weight / total_weight, 3) if total_weight else 1.0,
    }


def evidence_completeness(findings: list[Finding]) -> dict[str, float | int]:
    """Measure whether each finding carries both protocol states and a controlled rule."""
    required_relationships = {"prior_state", "establishes_change", "requires_review"}
    complete_count = sum(
        required_relationships <= {item.relationship for item in finding.evidence}
        and any(item.authority == "controlled_rule" for item in finding.evidence)
        for finding in findings
    )
    return {
        "evidence_complete_findings": complete_count,
        "evidence_completeness": round(complete_count / len(findings), 3) if findings else 1.0,
    }


def score_escalations(predicted_reasons: list[str], gold_reasons: list[str]) -> dict[str, float | int]:
    """Score fail-closed behaviour by reason, separately from finding accuracy."""
    predicted = set(predicted_reasons)
    gold = set(gold_reasons)
    true_positives = len(predicted & gold)
    false_positives = len(predicted - gold)
    false_negatives = len(gold - predicted)
    return {
        "escalation_true_positives": true_positives,
        "escalation_false_positives": false_positives,
        "escalation_false_negatives": false_negatives,
        "escalation_recall": round(true_positives / len(gold), 3) if gold else 1.0,
    }
