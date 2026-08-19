from __future__ import annotations

import json
from dataclasses import replace
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from app.context import StudyContext
from app.documents import ExtractedDocument
from app.models import (
    AssessmentResult,
    ChangeCategory,
    ChangeObject,
    Escalation,
    EvidenceItem,
    Finding,
    ImpactEdge,
    ImpactGraph,
)
from app.policy import select_rule, validate_rule
from app.risk import score_change

RULES_PATH = Path(__file__).resolve().parent.parent / "data" / "rules" / "clinical_operations.json"


def _changed_pairs(v1: str, v2: str) -> list[tuple[str, str]]:
    """Return traceable prior/current text pairs for changed protocol content."""
    before = v1.splitlines()
    after = v2.splitlines()
    pairs: list[tuple[str, str]] = []
    for tag, old_start, old_end, new_start, new_end in SequenceMatcher(None, before, after).get_opcodes():
        if tag == "equal":
            continue
        old_lines = before[old_start:old_end] or ["[no corresponding prior text]"]
        new_lines = after[new_start:new_end] or ["[content removed]"]
        for index, current_text in enumerate(new_lines):
            prior_text = old_lines[min(index, len(old_lines) - 1)]
            pairs.append((prior_text.strip(), current_text.strip()))
    return pairs


def _classify(text: str) -> ChangeCategory:
    lowered = text.lower()
    if any(token in lowered for token in ("inclusion", "exclusion", "ecog", "eligible")):
        return ChangeCategory.eligibility
    if any(token in lowered for token in ("visit", "week", "blood", "biopsy", "procedure")):
        return ChangeCategory.visit_procedure
    if any(token in lowered for token in ("dose", "dosing", "mg", "administration")):
        return ChangeCategory.dosing
    if any(token in lowered for token in ("endpoint", "outcome", "objective")):
        return ChangeCategory.endpoint
    return ChangeCategory.other


def _load_rules() -> list[dict[str, Any]]:
    with RULES_PATH.open(encoding="utf-8") as handle:
        rules = json.load(handle)["rules"]
    invalid_rules = {rule["id"]: validate_rule(rule) for rule in rules if validate_rule(rule)}
    if invalid_rules:
        raise ValueError(f"Controlled rule lifecycle metadata is incomplete: {invalid_rules}")
    return rules


def assess_with_graph(v1: str, v2: str, study_context: StudyContext | None = None) -> AssessmentResult:
    findings: list[Finding] = []
    changes: list[ChangeObject] = []
    edges: list[ImpactEdge] = []
    escalations: list[Escalation] = []
    rules = _load_rules()
    for prior_text, changed_text in _changed_pairs(v1, v2):
        classification_text = prior_text if changed_text == "[content removed]" else changed_text
        category = _classify(classification_text)
        selection = select_rule(rules, category.value, study_context)
        rule = selection.rule
        if rule is None:
            escalations.append(
                Escalation(
                    category=category,
                    prior_excerpt=prior_text,
                    current_excerpt=changed_text,
                    reason=selection.escalation_reason or "no_controlled_rule_for_category",
                )
            )
            continue
        risk_assessment = score_change(rule)
        change = ChangeObject.create(
            category=category,
            prior_excerpt=prior_text,
            current_excerpt=changed_text,
            risk_score=risk_assessment.score,
            risk_reasons=risk_assessment.reasons,
            requires_human_review=risk_assessment.requires_human_review,
        )
        changes.append(change)
        for index, artefact in enumerate(rule["impacts"]):
            owners = rule.get("owners", ["clinical_operations"])
            edges.append(
                ImpactEdge(
                    change_id=change.id,
                    artefact=artefact,
                    owner_role=owners[min(index, len(owners) - 1)],
                    required_action=rule.get("actions", {}).get(artefact, "review_and_update"),
                    evidence_rule_id=rule["id"],
                )
            )
        finding = Finding.create(category=category, risk=rule["risk"])
        findings.append(
            replace(
                finding,
                impacts=rule["impacts"],
                evidence=[
                    EvidenceItem(
                        source_type="protocol",
                        source_id="protocol-v1",
                        relationship="prior_state",
                        excerpt=prior_text,
                        authority="study_source",
                        version="v1",
                        applicability_score=1.0,
                    ),
                    EvidenceItem(
                        source_type="protocol",
                        source_id="protocol-v2",
                        relationship="establishes_change",
                        excerpt=changed_text,
                        authority="study_source",
                        version="v2",
                        applicability_score=1.0,
                    ),
                    EvidenceItem(
                        source_type="policy",
                        source_id=rule["id"],
                        relationship="requires_review",
                        excerpt=rule["rationale"],
                        authority=rule["authority"],
                        version=rule["version"],
                        url=rule["reference_url"],
                        applicability_score=1.0,
                    ),
                ],
            )
        )
    return AssessmentResult(
        findings=findings,
        changes=changes,
        impact_graph=ImpactGraph(changes=changes, edges=edges),
        escalations=escalations,
    )


def assess(v1: str, v2: str) -> list[Finding]:
    """Legacy baseline interface retained for existing callers and benchmark compatibility."""
    demo_context = StudyContext(jurisdiction="global_demo", study_phase="phase_2")
    return assess_with_graph(v1, v2, demo_context).findings


def assess_documents(
    v1: ExtractedDocument, v2: ExtractedDocument, study_context: StudyContext | None = None
) -> AssessmentResult:
    """Assess extracted document text and retain source locations for reviewer navigation."""
    result = assess_with_graph(v1.text, v2.text, study_context)
    prior_locations = {fragment.text: fragment.location for fragment in v1.fragments}
    current_locations = {fragment.text: fragment.location for fragment in v2.fragments}
    located_changes = [
        replace(
            change,
            prior_location=prior_locations.get(change.prior_excerpt),
            current_location=current_locations.get(change.current_excerpt),
        )
        for change in result.changes
    ]
    return AssessmentResult(
        findings=result.findings,
        changes=located_changes,
        impact_graph=ImpactGraph(changes=located_changes, edges=result.impact_graph.edges),
        escalations=result.escalations,
    )
