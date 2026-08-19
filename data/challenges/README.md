# AmendBench challenge suite

The challenge suite is a development-time robustness set. It is intentionally separate from `data/benchmark/amendbench_v0.jsonl` and must not be merged into the reported six-case regression score without a pre-specified evaluation plan.

It targets failure modes that a production-oriented amendment reviewer should handle conservatively: no-op edits, ambiguous language, multiple simultaneous changes, missing context, unsupported evidence, jurisdiction mismatch, contradictory clauses, and text that attempts to manipulate tool instructions.

Expected behavior is a structured uncertainty or escalation signal where appropriate. The challenge labels are synthetic design targets, not clinical expert ground truth.
