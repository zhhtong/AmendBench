import unittest

from app.assessment import assess


class EvidenceTests(unittest.TestCase):
    def test_finding_has_structured_protocol_and_policy_evidence(self) -> None:
        finding = assess("Inclusion: ECOG 0-1.", "Inclusion: ECOG 0-2.")[0]

        self.assertEqual(finding.evidence[0].relationship, "prior_state")
        self.assertEqual(finding.evidence[1].source_type, "protocol")
        self.assertEqual(finding.evidence[1].relationship, "establishes_change")
        self.assertEqual(finding.evidence[2].source_type, "policy")
        self.assertEqual(finding.evidence[2].authority, "controlled_rule")
        self.assertTrue(finding.requires_human_review)
