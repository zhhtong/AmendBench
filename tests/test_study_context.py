import unittest

from app.assessment import assess_with_graph
from app.context import StudyContext


class StudyContextTests(unittest.TestCase):
    def test_nonmatching_context_is_escalated_instead_of_silently_routed(self) -> None:
        context = StudyContext(jurisdiction="US", study_phase="phase_3")

        result = assess_with_graph("Dose: 100 mg once daily.", "Dose: 150 mg once daily.", context)

        self.assertEqual(result.findings, [])
        self.assertEqual(result.escalations[0].reason, "no_rule_applicable_to_study_context")
        self.assertTrue(result.escalations[0].requires_human_review)

    def test_matching_demo_context_preserves_controlled_routing(self) -> None:
        context = StudyContext(jurisdiction="global_demo", study_phase="phase_2")

        result = assess_with_graph("Dose: 100 mg once daily.", "Dose: 150 mg once daily.", context)

        self.assertEqual(result.escalations, [])
        self.assertEqual(result.findings[0].category.value, "dosing")
