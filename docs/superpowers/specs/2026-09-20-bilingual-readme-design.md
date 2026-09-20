# AmendBench Bilingual README Design

## Goal

Give Chinese clinical-operations, regulatory, quality, and healthcare-AI readers a clear entry point while preserving the detailed English README as the canonical technical reference.

## Design

- Add a visible `English | 简体中文` navigation line at the top of the English README and the new Chinese README.
- Add a concise Chinese value proposition and scope paragraph to the first screen of `README.md`.
- Create `README.zh-CN.md` as a focused Chinese companion covering the problem, current capabilities, 30-second Docker start, evidence and human-control model, research assets, feedback routes, related GuidelineOps-CN project, safety boundary, and links to detailed English documentation.
- Keep English as the canonical source for the full architecture, API, benchmark, evaluation, paper, MCP, and development reference.
- Preserve the distinction between the deterministic governed baseline and future LLM/RAG experimentation.
- Do not translate the synthetic benchmark score into a clinical-performance claim or describe the prototype as a validated regulatory system.

## Validation

- Confirm both language links resolve to tracked files.
- Run Markdown whitespace checks.
- Run the existing unit tests, benchmark validation, and challenge-schema checks before pushing.
- Confirm the remote CI result after pushing.

## Non-goals

- Translating every technical and paper document.
- Changing assessment, evidence, policy, MCP, HTTP, or storage behavior.
- Adding claims of compliance clearance, clinical validation, autonomous decision-making, or real-world protocol approval.
