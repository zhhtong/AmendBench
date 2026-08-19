# AmendBench v0 data card

## Purpose

This is a six-case, fully synthetic seed set for testing protocol-amendment impact workflows. It is not evidence of clinical performance and must not be used to train or validate a medical decision system.

## Schema

- `id`: immutable case identifier.
- `scope`: synthetic context only.
- `study_context` (optional): controlled jurisdiction and phase used to exercise routing scope.
- `gold_escalation_reasons` (optional): controlled reasons that should prevent automatic routing.
- `v1`, `v2`: protocol text pair.
- `gold_findings`: reviewer-authored expected category, risk, impacted artefacts, and role-routable `work_packages`.

## Annotation policy

Gold labels represent operational review obligations, not a compliance conclusion. Each work package specifies an artefact, accountable operational role, and required action. High-risk labels include eligibility, procedure, dose, and primary-endpoint changes because they may affect participant protection, data collection, or trial interpretation. The mapping is a transparent benchmark assumption to be replaced by dual independent clinical-operations annotation before publication.

## Limitations

The dataset is intentionally tiny, English-only, synthetic, and rule-aligned. It cannot establish generalisation, clinical validity, regulatory validity, or commercial readiness.
