import unittest

from app.risk import score_change


class RiskTests(unittest.TestCase):
    def test_high_risk_rule_routes_dosing_change_to_owners_with_reasons(self) -> None:
        rule = {
            "id": "CLN-DOSING-001",
            "risk": "high",
            "impacts": ["pharmacy_manual", "informed_consent_form"],
            "owners": ["clinical_operations", "pharmacy"],
            "actions": {"pharmacy_manual": "review_and_update", "informed_consent_form": "review_and_update"},
            "rationale": "Dose changes require review.",
        }

        assessment = score_change(rule)

        self.assertEqual(assessment.score, 85)
        self.assertTrue(assessment.requires_human_review)
        self.assertIn("Dose changes require review.", assessment.reasons)
        self.assertEqual(assessment.owners, ["clinical_operations", "pharmacy"])
