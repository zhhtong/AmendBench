# Evaluation protocol

## Purpose

AmendBench evaluates whether a system identifies a protocol change that should be routed for operational review. It does **not** evaluate whether an amendment is compliant, safe, medically appropriate, or approved by a regulator.

## Current seed benchmark

`data/benchmark/amendbench_v0.jsonl` contains six synthetic cases. It covers eligibility, visit/procedure, dosing, endpoint, administrative changes, and one out-of-scope-jurisdiction escalation. The reference implementation produces a risk-weighted recall of `1.0` because the cases were intentionally written to exercise the same transparent rule categories. This is a regression check, not a generalisation result.

## Metrics

- **Category true positives / false positives:** compares deduplicated predicted and gold categories.
- **Risk-weighted recall:** assigns high, medium, and low risk a weight of 4, 2, and 1. Missing a high-risk change therefore carries a larger penalty.
- **Impact-weighted routing recall:** checks whether a detected change is connected to the correct artefact, accountable role, and required action; each missed work package inherits its finding’s risk weight.
- **Evidence completeness:** requires prior protocol text, current protocol text, and a versioned controlled rule for every emitted finding.
- **Escalation recall:** measures whether cases that must not be automatically routed are escalated for the expected controlled reason. False positives and false negatives are reported separately.
- **Evidence completeness (next):** require both v1/v2 protocol excerpts, a versioned rule, resolvable source metadata, and a human-review route.
- **Abstention quality (next):** extend escalation scoring from reason matching to case-level adjudication by independent reviewers.

## Publication-grade expansion

Before presenting comparative claims, create a held-out benchmark of de-identified or synthetic protocol pairs. Each pair needs two independent clinical-operations annotations, adjudication, explicit source/rule provenance, and a split that prevents near-duplicate amendments crossing train/test boundaries. Compare at least: deterministic rules, retrieval-augmented generation, and evidence-constrained agent orchestration. Report error slices by change category, risk level, document length, and evidence availability.

## Reproducibility

Run `python -m app.benchmark` and `python -m unittest discover -s tests -v`. The project has no model/API dependency in the current baseline, so results are deterministic.
