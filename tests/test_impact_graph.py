import unittest

from app.assessment import assess_with_graph
from app.context import StudyContext
from app.models import ChangeCategory, ChangeObject, ImpactEdge, ImpactGraph


class ImpactGraphTests(unittest.TestCase):
    def test_graph_groups_actionable_edges_under_a_traceable_change(self) -> None:
        change = ChangeObject.create(
            category=ChangeCategory.dosing,
            prior_excerpt="Dose: 100 mg once daily.",
            current_excerpt="Dose: 150 mg once daily.",
            risk_score=85,
            risk_reasons=["High-risk dosing amendment."],
            requires_human_review=True,
        )
        edge = ImpactEdge(
            change_id=change.id,
            artefact="pharmacy_manual",
            owner_role="clinical_operations",
            required_action="review_and_update",
            evidence_rule_id="CLN-DOSING-001",
        )

        graph = ImpactGraph(changes=[change], edges=[edge])

        self.assertEqual(graph.edges_for(change.id), [edge])
        self.assertEqual(graph.changes[0].risk_score, 85)
        self.assertTrue(graph.changes[0].requires_human_review)

    def test_dosing_assessment_emits_routable_change_and_impact_edges(self) -> None:
        result = assess_with_graph(
            "Dose: 100 mg once daily.",
            "Dose: 150 mg once daily.",
            StudyContext("global_demo", "phase_2"),
        )

        self.assertEqual(result.changes[0].category, ChangeCategory.dosing)
        self.assertEqual(result.changes[0].risk_score, 85)
        self.assertEqual({edge.artefact for edge in result.impact_graph.edges}, {"pharmacy_manual", "informed_consent_form", "site_training"})
        self.assertIn("pharmacy", {edge.owner_role for edge in result.impact_graph.edges})
