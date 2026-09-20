# AmendBench Bilingual README Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a clear bilingual landing experience and a focused Chinese introduction for AmendBench.

**Architecture:** Keep `README.md` as the complete English technical reference and create `README.zh-CN.md` as the Chinese onboarding and project-positioning companion. Both files link to each other from the first screen.

**Tech Stack:** GitHub Markdown, Python 3.11+, unittest, Docker documentation.

---

### Task 1: Add the bilingual landing content

**Files:**
- Modify: `README.md`
- Create: `README.zh-CN.md`

- [ ] Add `[English](README.md) | [简体中文](README.zh-CN.md)` below both titles.
- [ ] Add a concise Chinese value proposition and research-prototype boundary near the top of `README.md`.
- [ ] Write the Chinese companion with: purpose, current capabilities, 30-second Docker start, controlled workflow, research assets, feedback routes, related project, safety, and detailed English documentation links.
- [ ] Preserve the distinction between the deterministic governed baseline and future LLM/RAG experimentation.
- [ ] Run `git diff --check` and confirm both relative language links target tracked files.
- [ ] Commit with `docs: add bilingual project introduction`.

### Task 2: Verify and publish

**Files:**
- Test: repository test and benchmark suites

- [ ] Run `python -m unittest discover -s tests -v`.
- [ ] Run `python -m app.benchmark`.
- [ ] Run `python scripts/validate_challenge_schema.py`.
- [ ] Review changed filenames for confidential protocols, participant data, credentials, binaries, or unrelated files.
- [ ] Merge to `main`, rerun verification, and push to `origin/main`.
- [ ] Confirm the remote commit and GitHub Actions result.
