# Controlled Agent contract

## Boundary

An LLM may propose `CandidateChange` objects only. Each proposed prior/current excerpt must exactly match a real protocol v1/v2 diff; otherwise the candidate is rejected with `candidate_not_grounded_in_diff`.

The candidate provider does not decide risk, compliance, artefact routing, or approval. `ControlledAssessmentAgent` delegates those outcomes to the deterministic assessment baseline, its versioned controlled rules, and the human-review gate.

## Provider contract

```python
def provider(v1: str, v2: str) -> list[CandidateChange]: ...
```

Future DeepSeek/OpenAI providers must return schema-validated candidate data, have no access to enterprise rule mutation, and log model identifier, prompt version, retrieval snapshots, latency, and cost outside the prompt content. Do not send proprietary or participant data to an external provider without an approved data-processing path.

## Why this design

This separation supports evaluation of model extraction quality while preventing a plausible but unsupported model response from creating an operational requirement. A rejected candidate is an auditable abstention signal, not a silent omission.
