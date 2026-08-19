# Simulated multi-reviewer validation set

This directory contains **synthetic role-play annotations**, not expert annotations and not clinical evidence. Two independent reviewer personas label the six AmendBench-v0 cases, then an explicit adjudication file records the conservative resolution. The exercise tests the data model, disagreement workflow, and statistics before real reviewers are recruited.

The personas are:

- `reviewer_clinops.jsonl`: clinical-operations/GCP reviewer
- `reviewer_regulatory_safety.jsonl`: regulatory and safety reviewer

`adjudicated.jsonl` is a simulated adjudication and must never be described as human ground truth. Run:

```text
python scripts/run_simulated_validation.py
```

The script reports categorical agreement and compares the simulated adjudication with the benchmark gold labels. It does not estimate clinical performance.
