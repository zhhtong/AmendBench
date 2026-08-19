# Baseline and ablation evaluation protocol

The current six-case result is a deterministic regression check. A publishable comparative experiment must pre-register the following arms and freeze the test set before tuning:

1. Empty baseline: emits no impacts and never escalates.
2. Keyword baseline: maps exact change keywords to a fixed domain list.
3. Deterministic AmendBench policy.
4. LLM-only: receives the version pair and context without retrieval or policy tools.
5. RAG-only: adds a frozen evidence snapshot but no impact graph or escalation policy.
6. Controlled Agent: uses the graph, typed tools, evidence state, and human-escalation policy.

Report per-case and macro-averaged precision, recall, F1, high-impact recall, escalation sensitivity, false-escalation rate, evidence validity, latency, token cost, and reviewer workload. For paired systems, report bootstrap confidence intervals over cases or clusters and preserve all errors for blinded adjudication. Never compare a model-enabled arm with the current deterministic score unless all inputs, labels, and test cases are held constant.
