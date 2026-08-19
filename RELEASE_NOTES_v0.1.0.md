# AmendBench v0.1.0

AmendBench v0.1.0 is the first public release of a controlled, evidence-aware workflow for clinical-trial protocol amendment impact assessment.

## What is included

- A local web demo and HTTP API.
- A deterministic reference workflow that maps protocol changes to impacted artefacts, accountable roles, evidence state, risk reasons, and human-review escalation.
- Docker Compose for reproducible startup.
- 56 automated tests and a GitHub Actions CI pipeline.
- A six-case synthetic regression benchmark and separate eight-case robustness challenge suite.
- A research-paper package with model card, threat model, evaluation protocols, and reusable reviewer-agent prompts.

## What is not claimed

This release does not claim clinical utility, regulatory compliance, expert inter-rater reliability, production validation, or generalization beyond the synthetic benchmark. Do not upload confidential protocol, participant, or patient data to a public deployment.

## Try it

```powershell
docker compose up --build
```

Then open `http://127.0.0.1:8000` and run the oncology demo.
