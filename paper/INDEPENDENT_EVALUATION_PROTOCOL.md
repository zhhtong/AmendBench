# Protocol for Independent Evaluation of AmendBench

## Objective

Evaluate whether a frozen AmendBench release identifies operational impacts and review-escalation needs in de-identified protocol amendments relative to independently adjudicated expert reference labels.

## Study design

Retrospective, blinded, multi-reviewer diagnostic-accuracy and workflow study. This protocol is proposed future work; no results are reported in the accompanying manuscript.

## Population and sampling

- Unit: one protocol amendment package and its immediately preceding approved protocol version.
- Include: amendments covering eligibility, dose/regimen, visit schedule, safety monitoring, endpoint, consent, or operational-system impacts.
- Stratify by study phase and amendment family; reserve at least one stratum or time period for locked external/temporal testing.
- Exclude any package that cannot be de-identified or released under the study's data-governance approval.

## Reference standard

At least two reviewers drawn from clinical operations, regulatory affairs, data management, pharmacovigilance/safety, or quality independently label impact domains, evidence needs, severity, and escalation necessity. An adjudicator resolves disagreement without seeing system output. Report inter-rater agreement before adjudication.

## Systems compared

1. Usual structured human review, if practicable.
2. Deterministic AmendBench reference workflow.
3. LLM-only text assessment.
4. Retrieval-augmented LLM assessment.
5. Controlled LLM-assisted AmendBench workflow.

Freeze all source snapshots, code, prompts, models, tool contracts, and decoding parameters before the held-out run. Do not tune on the held-out set.

## Outcomes

Primary: high-impact domain recall and precision on the locked test set.

Secondary: overall domain precision/recall/F1; escalation sensitivity and false-escalation rate; evidence-validity rate adjudicated by experts; severity-weighted false-negative rate; time to complete review; user overrides; usability; and error types.

## Safety and governance

All system outputs are advisory. Qualified reviewers retain all decisions. Do not use outputs to implement an amendment, communicate with participants, or make a regulatory submission. Define a pause rule before the study: suspend a system arm if it produces a material missed impact that the adjudication panel judges potentially consequential and not adequately mitigated by the study workflow.

## Analysis

Report confidence intervals, denominators, per-domain confusion matrices, stratified results, and all excluded cases. Analyze paired comparisons where the same amendment is assessed by multiple systems. Publish the annotation guide, non-sensitive evaluation code, version identifiers, and a redacted error taxonomy.
