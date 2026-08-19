# AmendBench paper package

This folder contains the complete, reproducible manuscript for the project. It is deliberately written as a **methods and benchmark paper**, not as a clinical-validation claim. The submission gate is in `SUBMISSION_CHECKLIST.md`; reusable review-agent prompts are in `agents/`.

The independent evaluation, baseline/ablation, challenge-suite, model-card, and threat-model artifacts are in the repository root under `paper/`, `data/challenges/`, and `docs/`.

## Build

Use a TeX distribution with `pdflatex` and `bibtex` installed:

```text
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

The reported benchmark contains six versioned synthetic cases in `../data/benchmark/amendbench_v0.jsonl`. The manuscript must be revised before any claim based on expert-annotated or production data is added.

## Recommended release sequence

1. Upload this paper package with the tagged code and benchmark data to GitHub.
2. Add a Zenodo release DOI when a stable public GitHub release is created.
3. Submit the manuscript as a preprint only after author names, affiliations, conflict-of-interest and data-availability statements are finalised.
