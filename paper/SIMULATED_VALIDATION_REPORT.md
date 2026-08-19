# Simulated reviewer validation report

This is a software/process demonstration. It is not expert review, clinical validation, or evidence of safety.

Two independent role prompts were instantiated over the six synthetic benchmark cases: a clinical-operations/GCP reviewer and a regulatory/safety reviewer. They produced separate JSONL annotations, and a conservative simulated adjudication resolved differences. The exercise intentionally introduces plausible disagreements: the regulatory reviewer adds a regulatory-strategy impact for eligibility and dose changes, while the clinical-operations reviewer adds site-training impact for a new blood draw. Both reviewers escalate the out-of-policy US dose case rather than treating missing rules as no impact.

Run `python scripts/run_simulated_validation.py` to calculate categorical agreement. The resulting kappa values describe agreement between two synthetic personas only. They must not be reported as inter-rater reliability for medical experts.

The next valid step is to replace these files with blinded annotations from at least two qualified reviewers and preserve the role-play files as a separate development artifact.
