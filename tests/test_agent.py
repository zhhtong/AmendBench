import unittest

from app.agent import CandidateChange, ControlledAssessmentAgent
from app.context import StudyContext
from app.models import ChangeCategory


class AgentTests(unittest.TestCase):
    def test_agent_accepts_candidate_only_when_it_is_grounded_in_protocol_diff(self) -> None:
        candidate = CandidateChange(
            category=ChangeCategory.dosing,
            prior_excerpt="Dose: 100 mg once daily.",
            current_excerpt="Dose: 150 mg once daily.",
            rationale="A dose level changed.",
        )
        agent = ControlledAssessmentAgent(candidate_provider=lambda v1, v2: [candidate])

        result = agent.evaluate("Dose: 100 mg once daily.", "Dose: 150 mg once daily.", StudyContext("global_demo", "phase_2"))

        self.assertEqual(len(result.accepted_candidates), 1)
        self.assertEqual(result.rejected_candidates, [])
        self.assertEqual(result.assessment.changes[0].category, ChangeCategory.dosing)

    def test_agent_rejects_ungrounded_candidate_and_keeps_deterministic_assessment(self) -> None:
        hallucinated = CandidateChange(
            category=ChangeCategory.endpoint,
            prior_excerpt="Primary endpoint: response rate.",
            current_excerpt="Primary endpoint: overall survival.",
            rationale="Invented by a model.",
        )
        agent = ControlledAssessmentAgent(candidate_provider=lambda v1, v2: [hallucinated])

        result = agent.evaluate("Dose: 100 mg once daily.", "Dose: 150 mg once daily.", StudyContext("global_demo", "phase_2"))

        self.assertEqual(result.accepted_candidates, [])
        self.assertEqual(result.rejected_candidates[0].reason, "candidate_not_grounded_in_diff")
        self.assertEqual(result.assessment.changes[0].category, ChangeCategory.dosing)
