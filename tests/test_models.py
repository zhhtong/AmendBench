import unittest


class FindingTests(unittest.TestCase):
    def test_high_risk_eligibility_finding_requires_human_review(self) -> None:
        from app.models import ChangeCategory, Finding

        finding = Finding.create(ChangeCategory.eligibility, "high")

        self.assertIs(finding.category, ChangeCategory.eligibility)
        self.assertEqual(finding.risk, "high")
        self.assertTrue(finding.requires_human_review)
        self.assertEqual(finding.evidence, [])
        self.assertEqual(finding.impacts, [])

    def test_non_high_risk_finding_does_not_require_human_review(self) -> None:
        from app.models import ChangeCategory, Finding

        finding = Finding.create(ChangeCategory.eligibility, "medium")

        self.assertFalse(finding.requires_human_review)
