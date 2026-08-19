from dataclasses import dataclass, field
from enum import StrEnum
from uuid import uuid4


class ChangeCategory(StrEnum):
    eligibility = "eligibility"
    visit_procedure = "visit_procedure"
    dosing = "dosing"
    endpoint = "endpoint"
    other = "other"


@dataclass(frozen=True)
class EvidenceItem:
    source_type: str
    source_id: str
    relationship: str
    excerpt: str
    authority: str
    version: str
    url: str | None = None
    applicability_score: float = 1.0


@dataclass
class ChangeObject:
    """A traceable protocol change before it is routed into operational work."""

    id: str
    category: ChangeCategory
    prior_excerpt: str
    current_excerpt: str
    risk_score: int
    risk_reasons: list[str] = field(default_factory=list)
    requires_human_review: bool = False
    prior_location: str | None = None
    current_location: str | None = None

    @classmethod
    def create(
        cls,
        category: ChangeCategory,
        prior_excerpt: str,
        current_excerpt: str,
        risk_score: int,
        risk_reasons: list[str],
        requires_human_review: bool,
    ) -> "ChangeObject":
        return cls(
            id=str(uuid4()),
            category=category,
            prior_excerpt=prior_excerpt,
            current_excerpt=current_excerpt,
            risk_score=risk_score,
            risk_reasons=risk_reasons,
            requires_human_review=requires_human_review,
        )


@dataclass(frozen=True)
class ImpactEdge:
    """One required operational action caused by a protocol change."""

    change_id: str
    artefact: str
    owner_role: str
    required_action: str
    evidence_rule_id: str


@dataclass
class ImpactGraph:
    changes: list[ChangeObject] = field(default_factory=list)
    edges: list[ImpactEdge] = field(default_factory=list)

    def edges_for(self, change_id: str) -> list[ImpactEdge]:
        return [edge for edge in self.edges if edge.change_id == change_id]


@dataclass(frozen=True)
class Escalation:
    category: ChangeCategory
    prior_excerpt: str
    current_excerpt: str
    reason: str
    owner_role: str = "clinical_operations_governance"
    requires_human_review: bool = True
    id: str = field(default_factory=lambda: str(uuid4()))
    disposition: str = "pending"


@dataclass
class AssessmentResult:
    findings: list["Finding"] = field(default_factory=list)
    changes: list[ChangeObject] = field(default_factory=list)
    impact_graph: ImpactGraph = field(default_factory=ImpactGraph)
    escalations: list[Escalation] = field(default_factory=list)


@dataclass
class Finding:
    id: str
    category: ChangeCategory
    risk: str
    evidence: list[EvidenceItem] = field(default_factory=list)
    impacts: list[str] = field(default_factory=list)
    requires_human_review: bool = False

    @classmethod
    def create(cls, category: ChangeCategory, risk: str) -> "Finding":
        return cls(
            id=str(uuid4()),
            category=category,
            risk=risk,
            requires_human_review=risk == "high",
        )
