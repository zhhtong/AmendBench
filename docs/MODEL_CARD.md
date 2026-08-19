# AmendBench reference system card

## System identity

AmendBench is an open-source protocol-amendment impact-assessment workflow. The released reference benchmark uses deterministic parsing, versioned rules, structured evidence state, risk policy, and audit records. It is not a clinical prediction model and does not make treatment or regulatory decisions.

## Intended use

Qualified clinical-operations, regulatory, data-management, safety, and quality reviewers may use it to structure a pre-decision internal review packet. The output is advisory and requires documented human review.

## Out-of-scope use

Do not use it as the sole basis for amendment approval, ethics submission, participant re-consent, regulatory communication, safety decisions, clinical management, or patient-facing communication.

## Data

The released benchmark and simulated reviewer annotations are synthetic. They contain no patient-level or proprietary trial data. Their scores do not estimate real-world performance.

## Performance evidence

The reference run reports a six-case, rule-aligned regression check. It has no independent test set, expert labels, external validation, comparator, usability study, or prospective evaluation. Challenge cases are synthetic development targets and are reported separately.

## Risks and mitigations

- False negatives: high-impact changes could be missed; require human review and independent evaluation before deployment.
- False positives: review burden may increase; measure workload and false-escalation rate.
- Evidence errors: retrieved material may be outdated or inapplicable; preserve source identity, retrieval time, and evidence status.
- Automation bias: reviewers may over-trust a structured report; expose uncertainty, assumptions, missing evidence, and escalation reasons.
- Data leakage: do not send confidential protocol content to an unapproved model or connector.

## Change management

Any change to rules, sources, prompts, models, tool contracts, or UI is a new system version. Re-run the regression suite, challenge suite, security checks, and an appropriately independent evaluation before changing intended-use claims.
