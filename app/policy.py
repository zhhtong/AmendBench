from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime

from app.context import StudyContext, rule_applies

REQUIRED_LIFECYCLE_FIELDS = (
    "policy_owner",
    "approval_status",
    "effective_date",
    "review_due_date",
    "jurisdictions",
    "study_phases",
)


def validate_rule(rule: dict) -> list[str]:
    """Return missing or invalid lifecycle fields for a controlled routing rule."""
    errors = [field for field in REQUIRED_LIFECYCLE_FIELDS if not rule.get(field)]
    if errors:
        return errors
    try:
        effective_date = date.fromisoformat(rule["effective_date"])
        review_due_date = date.fromisoformat(rule["review_due_date"])
    except ValueError:
        return ["invalid_date"]
    if review_due_date <= effective_date:
        return ["review_due_date"]
    return []


@dataclass(frozen=True)
class RuleSelection:
    rule: dict | None
    escalation_reason: str | None = None


def select_rule(rules: list[dict], category: str, context: StudyContext | None) -> RuleSelection:
    """Select exactly one effective policy rule or return an explicit escalation reason."""
    category_rules = [rule for rule in rules if rule["category"] == category]
    if not category_rules:
        return RuleSelection(None, "no_controlled_rule_for_category")
    if context is None:
        return RuleSelection(None, "study_context_required_for_controlled_routing")
    scoped_rules = [rule for rule in category_rules if rule_applies(rule, context)]
    if not scoped_rules:
        return RuleSelection(None, "no_rule_applicable_to_study_context")
    as_of_date = date.fromisoformat(context.as_of_date) if context.as_of_date else datetime.now(UTC).date()
    effective_rules = [
        rule
        for rule in scoped_rules
        if rule["approval_status"] in {"approved", "demo_controlled"}
        and date.fromisoformat(rule["effective_date"]) <= as_of_date < date.fromisoformat(rule["review_due_date"])
    ]
    if not effective_rules:
        return RuleSelection(None, "rule_not_effective_or_approved")
    if len(effective_rules) > 1:
        return RuleSelection(None, "conflicting_controlled_rules")
    return RuleSelection(effective_rules[0])
