# Contributing to AmendBench

## Scope

Contributions should improve traceable protocol-amendment impact assessment, evidence provenance, benchmark quality, or reproducibility. This repository is not a venue for medical advice, regulatory determinations, or patient-level data.

## Before opening a pull request

1. Use only public, synthetic, or explicitly authorised material.
2. Do not add proprietary protocol text, personal data, or credentials.
3. Add a regression test for a changed behaviour.
4. Run `python -m unittest discover -s tests -v`.
5. For a new rule, document its owner, effective version, scope, source URL, and why it may support the stated claim type.
6. For borrowed code or patterns, update `REFERENCES.md` with exact upstream version and licence information.

## Benchmark contributions

Benchmark cases must state whether they are synthetic, public, or de-identified under an approved process. Labels should describe a review-routing expectation, not a compliance conclusion. Proposed real-world cases need provenance, independent annotation, and adjudication before inclusion in a published evaluation split.

## Code style

Keep the prototype dependency-light, deterministic where possible, and explicit about uncertainty. A tool should block or route to human review when evidence is insufficient rather than silently infer an obligation.
