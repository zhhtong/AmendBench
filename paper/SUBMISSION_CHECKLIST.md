# Preprint Submission Checklist

## Manuscript integrity

- [ ] Replace anonymous author names, affiliations, corresponding author, and date.
- [ ] Verify every reported metric against the tagged release; do not copy the current values after changing benchmark, rules, or code.
- [ ] Complete CRediT, funding, conflict-of-interest, and data/code-availability statements.
- [ ] Obtain at least one independent clinical-operations/GCP review of the final PDF.
- [ ] Ensure the title and abstract retain the words `synthetic`, `reference`, or equivalent scope language.

## Reproducibility

- [ ] Create a Git tag, GitHub release, and immutable archive (for example, Zenodo DOI).
- [ ] Record the commit hash, benchmark hash, environment, and run timestamp.
- [ ] Run the unit/integration suite and benchmark from a clean environment.
- [ ] Build and smoke-test the Docker image from the release tag.
- [ ] Add a model card and prompt/tool snapshot before publishing any LLM-enabled result.

## Publication route

- [ ] Produce `main.pdf` from `main.tex` and visually inspect tables, citations, and figure resolution.
- [ ] Upload the PDF and source to arXiv only after the above evidence is frozen.
- [ ] Link the preprint, release archive, and GitHub repository bidirectionally.

This is a methods-and-benchmark manuscript. Do not select a clinical-validation category or make a clinical-effectiveness claim without an independent study.
