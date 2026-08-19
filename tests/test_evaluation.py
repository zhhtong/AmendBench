import unittest

from app.evaluation import (
    evidence_completeness,
    score_escalations,
    score_findings,
    score_impact_routing,
)
from app.models import ChangeCategory, EvidenceItem, Finding, ImpactEdge


class EvaluationTests(unittest.TestCase):
    def test_high_risk_miss_has_larger_penalty_than_low_risk_miss(self) -> None:
        predicted = [Finding.create(ChangeCategory.eligibility, "high")]
        gold = [
            {"category": "eligibility", "risk": "high"},
            {"category": "endpoint", "risk": "low"},
        ]

        metrics = score_findings(predicted, gold)

        self.assertEqual(metrics["true_positives"], 1)
        self.assertEqual(metrics["weighted_recall"], 0.8)

    def test_missed_high_risk_work_package_has_larger_routing_penalty(self) -> None:
        predicted = [
            ImpactEdge("change-1", "trial_master_file", "clinical_operations", "review_and_update", "CLN-ADMIN-001")
        ]
        gold = [
            {
                "risk": "high",
                "work_packages": [
                    {"artefact": "pharmacy_manual", "owner_role": "pharmacy", "required_action": "review_and_update"}
                ],
            },
            {
                "risk": "low",
                "work_packages": [
                    {"artefact": "trial_master_file", "owner_role": "clinical_operations", "required_action": "review_and_update"}
                ],
            },
        ]

        metrics = score_impact_routing(predicted, gold)

        self.assertEqual(metrics["impact_true_positives"], 1)
        self.assertEqual(metrics["impact_weighted_recall"], 0.2)

    def test_evidence_completeness_requires_prior_current_and_controlled_rule(self) -> None:
        complete = Finding.create(ChangeCategory.eligibility, "high")
        complete.evidence = [
            EvidenceItem("protocol", "protocol-v1", "prior_state", "old", "study_source", "v1"),
            EvidenceItem("protocol", "protocol-v2", "establishes_change", "new", "study_source", "v2"),
            EvidenceItem("policy", "CLN-ELIGIBILITY-001", "requires_review", "rule", "controlled_rule", "1.1"),
        ]
        incomplete = Finding.create(ChangeCategory.endpoint, "high")
        incomplete.evidence = [
            EvidenceItem("protocol", "protocol-v2", "establishes_change", "new", "study_source", "v2")
        ]

        metrics = evidence_completeness([complete, incomplete])

        self.assertEqual(metrics["evidence_complete_findings"], 1)
        self.assertEqual(metrics["evidence_completeness"], 0.5)

    def test_escalation_score_penalizes_unsupported_auto_routing_and_missed_abstention(self) -> None:
        metrics = score_escalations(
            predicted_reasons=["no_rule_applicable_to_study_context", "unexpected_escalation"],
            gold_reasons=["no_rule_applicable_to_study_context", "conflicting_controlled_rules"],
        )

        self.assertEqual(metrics["escalation_true_positives"], 1)
        self.assertEqual(metrics["escalation_false_positives"], 1)
        self.assertEqual(metrics["escalation_false_negatives"], 1)
        self.assertEqual(metrics["escalation_recall"], 0.5)
