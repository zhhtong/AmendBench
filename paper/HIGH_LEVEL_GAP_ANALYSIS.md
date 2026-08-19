# What Separates This Draft from a High-Level Medical AI Paper

## Current status

The manuscript is suitable, after author and release completion, as an open-source **methods and reproducibility preprint**. It is not yet a high-level medical-AI evidence paper. The difference is empirical, not stylistic.

| Dimension | Current evidence | High-level expectation | Required next step |
|---|---|---|---|
| Data | 6 synthetic, rule-aligned cases | Representative, independently partitioned real/de-identified cases | Establish governed dataset access and a locked test set |
| Ground truth | Hand-authored expected outputs | Independent, multi-expert annotation and adjudication | Recruit clinical operations, regulatory, data-management and safety reviewers |
| Comparators | Deterministic reference only | Human workflow; LLM-only; RAG; controlled-agent ablations | Run the independent evaluation protocol |
| Metrics | Recall-oriented regression metrics | Precision, recall, F1, calibration, evidence validity, time, usability, error severity | Pre-register metrics and safety rules |
| Generalization | None claimed | Stratified external or temporal validation | Hold out study programs, sponsors, or time periods |
| Human factors | Not tested | Automation-bias, trust, workload and override analysis | Conduct a simulated-review study before live deployment |
| Governance | Architectural controls documented | Validation, access controls, monitoring and change control demonstrated | Build a controlled pilot under sponsor governance |

## Honest publication positioning

Use the current paper for arXiv, an AI-for-health workshop demonstration, a software/demo track, or a reproducible-agent benchmark discussion. Do **not** position it as evidence that the system improves clinical trials or meets regulatory requirements.

## Credible route to a stronger paper

1. Lock `v0.1` code, policy and source snapshot.
2. Obtain 50--100 de-identified historical amendment packages across at least three amendment families.
3. Define annotation guidance and measure inter-rater agreement before adjudication.
4. Freeze a held-out test set before model or prompt tuning.
5. Compare deterministic, LLM-only, RAG, and controlled-agent variants against expert review.
6. Report false-negative severity, not only aggregate recall; report false-positive review burden.
7. Run a prospective simulated-review study with qualified users and analyze overrides and automation bias.
8. Seek independent replication or temporal/external testing before making operational-effectiveness claims.

Completing this program would move the work from a strong portfolio artifact toward a competitive medical-informatics or clinical-AI methods submission.
