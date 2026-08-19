from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StudyContext:
    jurisdiction: str
    study_phase: str
    therapeutic_area: str | None = None
    enrollment_status: str | None = None
    as_of_date: str | None = None


def rule_applies(rule: dict, context: StudyContext | None) -> bool:
    if context is None:
        return True
    return context.jurisdiction in rule["jurisdictions"] and context.study_phase in rule["study_phases"]
