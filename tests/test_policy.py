import unittest

from app.context import StudyContext
from app.policy import select_rule, validate_rule


class PolicyTests(unittest.TestCase):
    def test_controlled_rule_requires_lifecycle_metadata(self) -> None:
        rule = {
            "id": "CLN-DOSING-001",
            "policy_owner": "clinical_operations_governance",
            "approval_status": "demo_controlled",
            "effective_date": "2026-08-01",
            "review_due_date": "2027-08-01",
            "jurisdictions": ["global_demo"],
            "study_phases": ["phase_1", "phase_2", "phase_3"],
        }

        self.assertEqual(validate_rule(rule), [])

    def test_rule_without_policy_owner_is_rejected(self) -> None:
        rule = {
            "id": "CLN-DOSING-001",
            "approval_status": "demo_controlled",
            "effective_date": "2026-08-01",
            "review_due_date": "2027-08-01",
            "jurisdictions": ["global_demo"],
            "study_phases": ["phase_1"],
        }

        self.assertIn("policy_owner", validate_rule(rule))

    def test_multiple_effective_rules_for_same_category_are_reported_as_conflict(self) -> None:
        rule = {
            "id": "CLN-DOSING-001",
            "category": "dosing",
            "policy_owner": "clinical_operations_governance",
            "approval_status": "demo_controlled",
            "effective_date": "2026-08-01",
            "review_due_date": "2027-08-01",
            "jurisdictions": ["global_demo"],
            "study_phases": ["phase_2"],
        }

        selection = select_rule([rule, rule | {"id": "CLN-DOSING-002"}], "dosing", StudyContext("global_demo", "phase_2", as_of_date="2026-08-19"))

        self.assertIsNone(selection.rule)
        self.assertEqual(selection.escalation_reason, "conflicting_controlled_rules")

    def test_expired_rule_is_not_routed(self) -> None:
        rule = {
            "id": "CLN-DOSING-001",
            "category": "dosing",
            "policy_owner": "clinical_operations_governance",
            "approval_status": "demo_controlled",
            "effective_date": "2025-01-01",
            "review_due_date": "2025-12-31",
            "jurisdictions": ["global_demo"],
            "study_phases": ["phase_2"],
        }

        selection = select_rule([rule], "dosing", StudyContext("global_demo", "phase_2", as_of_date="2026-08-19"))

        self.assertEqual(selection.escalation_reason, "rule_not_effective_or_approved")

    def test_rule_selection_requires_study_context(self) -> None:
        rule = {
            "id": "CLN-DOSING-001",
            "category": "dosing",
            "policy_owner": "clinical_operations_governance",
            "approval_status": "demo_controlled",
            "effective_date": "2026-08-01",
            "review_due_date": "2027-08-01",
            "jurisdictions": ["global_demo"],
            "study_phases": ["phase_2"],
        }

        selection = select_rule([rule], "dosing", None)

        self.assertIsNone(selection.rule)
        self.assertEqual(selection.escalation_reason, "study_context_required_for_controlled_routing")
