import unittest

from app.assessment import assess


class AssessmentTests(unittest.TestCase):
    def test_eligibility_change_has_protocol_and_rule_evidence(self) -> None:
        findings = assess("Inclusion: ECOG 0-1.", "Inclusion: ECOG 0-2.")

        self.assertEqual(findings[0].category.value, "eligibility")
        self.assertEqual(len(findings[0].evidence), 3)
        self.assertEqual(findings[0].evidence[0].source_id, "protocol-v1")
        self.assertEqual(findings[0].evidence[1].source_id, "protocol-v2")
        self.assertTrue(findings[0].requires_human_review)

    def test_deleted_dosing_text_is_routed_using_the_prior_protocol_state(self) -> None:
        findings = assess("Dose: 150 mg once daily.", "")

        self.assertEqual(findings[0].category.value, "dosing")
        self.assertEqual(findings[0].evidence[0].excerpt, "Dose: 150 mg once daily.")
        self.assertEqual(findings[0].evidence[1].excerpt, "[content removed]")
