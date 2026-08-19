from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from app.assessment import _changed_pairs, assess_with_graph
from app.context import StudyContext
from app.models import AssessmentResult, ChangeCategory


@dataclass(frozen=True)
class CandidateChange:
    """A model-proposed change that is not trusted until grounded in the source diff."""

    category: ChangeCategory
    prior_excerpt: str
    current_excerpt: str
    rationale: str


@dataclass(frozen=True)
class RejectedCandidate:
    candidate: CandidateChange
    reason: str


@dataclass
class ControlledAgentResult:
    assessment: AssessmentResult
    accepted_candidates: list[CandidateChange] = field(default_factory=list)
    rejected_candidates: list[RejectedCandidate] = field(default_factory=list)


CandidateProvider = Callable[[str, str], list[CandidateChange]]


class ControlledAssessmentAgent:
    """Fail-closed orchestration around a model-provided candidate extractor.

    A provider may be backed by an LLM, but candidate text must match a real v1/v2
    diff before it is retained. Controlled rules remain the only source that emits
    operational actions and human-review routing.
    """

    def __init__(self, candidate_provider: CandidateProvider) -> None:
        self.candidate_provider = candidate_provider

    def evaluate(self, v1: str, v2: str, study_context: StudyContext | None = None) -> ControlledAgentResult:
        diff_pairs = set(_changed_pairs(v1, v2))
        accepted: list[CandidateChange] = []
        rejected: list[RejectedCandidate] = []
        for candidate in self.candidate_provider(v1, v2):
            if (candidate.prior_excerpt, candidate.current_excerpt) in diff_pairs:
                accepted.append(candidate)
            else:
                rejected.append(RejectedCandidate(candidate, "candidate_not_grounded_in_diff"))
        return ControlledAgentResult(
            assessment=assess_with_graph(v1, v2, study_context),
            accepted_candidates=accepted,
            rejected_candidates=rejected,
        )
