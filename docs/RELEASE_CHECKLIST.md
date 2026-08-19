# Release checklist

## Repository quality

- [ ] All tests pass with `python -m unittest discover -s tests -v`.
- [ ] The browser demo and `/api/assess` route work from a clean checkout.
- [ ] The README screenshots/demo data contain no confidential material.
- [ ] Docker build has been verified on a machine with Docker available.
- [ ] Third-party code, models, and datasets have exact licence and attribution records.

## Safety and governance

- [ ] Source-policy rules have an owner, effective version, scope, and review date.
- [ ] Live MCP connectors have terms-of-use, rate limits, schema validation, and retrieval logging documented.
- [ ] Every high-risk output has a human-review route.
- [ ] Audit persistence, authentication, role controls, and secrets management are implemented before production use.

## Research claims

- [ ] Synthetic regression results are labelled as synthetic and rule-aligned.
- [ ] Held-out evaluation cases use independent annotation and adjudication.
- [ ] Baseline definitions, prompts/model versions, retrieval snapshots, and random seeds are published.
- [ ] Error analysis and abstention behaviour are reported alongside aggregate metrics.
- [ ] No paper or README claim implies regulatory validation without supporting evidence.
