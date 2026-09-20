# AmendBench

[English](README.md) | [简体中文](README.zh-CN.md)

**A traceable, human-controlled workflow for assessing the downstream impact of clinical-trial protocol amendments.**

**用于评估临床试验方案修订下游影响的可追溯、人工负责型工作流。** AmendBench 比较两个方案版本，把受控变更转化为可复核的影响工作包，包括受影响文件、责任角色、必要行动、证据、风险原因和人工升级路径。它是基于合成数据的研究原型，不是经过验证的临床、法律、法规或生产决策系统。完整中文介绍见 [`README.zh-CN.md`](README.zh-CN.md)。

[![CI](https://github.com/zhhtong/AmendBench/actions/workflows/ci.yml/badge.svg)](https://github.com/zhhtong/AmendBench/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-research%20prototype-orange)

> [!IMPORTANT]
> This research prototype uses synthetic, rule-aligned data. It is **not** a validated clinical, legal, regulatory, or production decision system.

AmendBench compares two protocol versions and turns controlled changes into reviewable impact work packages: affected artefacts, accountable roles, required actions, protocol and policy evidence, risk reasons, and mandatory human escalation when context or rules are insufficient. It runs locally without a model API key or external service.

## What you can evaluate today

- Deterministic protocol-version diff and controlled change categories.
- Protocol excerpts and versioned policy evidence for every finding.
- Impact Graph routing to affected artefacts, owners, and required actions.
- Fail-closed escalation for missing, conflicting, expired, or out-of-scope rules.
- Human disposition, hash-chained audit records, benchmark cases, HTTP API, and Docker demo.

## 30-second quick start

```powershell
git clone https://github.com/zhhtong/AmendBench.git
cd AmendBench
docker compose up --build
```

Open `http://127.0.0.1:8000`, choose **Load oncology demo**, and select **Run impact assessment**.

## Feedback wanted

Clinical-operations, regulatory-affairs, quality, biostatistics, and clinical-AI reviewers are invited to comment on:

1. Which downstream artefacts or accountable roles are missing?
2. Are the escalation conditions and risk reasons realistic?
3. Which synthetic amendment cases would make the benchmark more useful?

Use [GitHub Discussions](https://github.com/zhhtong/AmendBench/discussions) for open-ended feedback and [Issues](https://github.com/zhhtong/AmendBench/issues/new/choose) for reproducible defects or scoped proposals. Do not submit confidential protocols, participant or patient data, proprietary SOP content, credentials, or secrets.

**Related project:** [GuidelineOps-CN](https://github.com/zhhtong/guidelineops-cn) provides provenance-first metadata and knowledge-governance workflows for Chinese clinical guidelines and related documents. The projects are complementary; they are not currently integrated.

## Why people build Agents like this

Most AI demos stop at a plausible answer. Regulated operations need a reviewable process.

| Typical LLM demo | AmendBench reference workflow |
|---|---|
| Free-form answer | Structured impact work packages |
| Implicit reasoning | Protocol excerpts + versioned policy evidence |
| Missing context may look like ``no issue'' | Missing/conflicting/expired policy fails closed into an escalation |
| Model can appear to decide | Qualified reviewers retain every decision |
| Hard to regression-test | Versioned benchmark, challenge suite, audit records, Docker deployment |

The project is deliberately designed as a foundation for safe LLM/RAG experimentation: a future model may propose candidates, but only the governed policy layer creates work packages or releases workflow actions.

## Why this exists

Protocol amendments can affect consent forms, eCRFs, site training, visit schedules, statistical analysis, and governance. A useful AI workflow must expose its evidence and route high-risk findings to people; it must not claim that a study is compliant.

The core output is an **impact work package**, not an ungrounded model answer:

`protocol change → risk reasons → impacted artefact → accountable role → required action → rule evidence → human review`

## Architecture

```mermaid
flowchart TD
  P1["Protocol v1"] --> D["Traceable diff and category extraction"]
  P2["Protocol v2"] --> D
  C["Study context"] --> G["Controlled routing governor"]
  D --> G
  R["Versioned enterprise rules"] --> G
  E["Evidence MCP gateway"] -. context only .-> G
  G -->|"Rule valid"| I["Impact Graph"]
  G -->|"No context, conflict, expired, or no rule"| H["Persistent human escalation"]
  I --> Q["Human review and disposition"]
  H --> Q
  Q -->|"All items dispositioned"| W["Workflow MCP gateway"]
  W --> J["Local Jira / CTMS / eTMF adapter"]
  Q --> A["Hash-chained audit record and report"]
  W --> A
```

The architecture source is [`docs/architecture.mmd`](docs/architecture.mmd). The model can propose candidate changes or retrieve permitted context, but only controlled rules create work packages; every uncertain route becomes a reviewable escalation.

## MVP capabilities

- Deterministic version diff and controlled semantic categories.
- Versioned policy rules in `data/rules/`.
- Protocol evidence plus policy evidence for every emitted finding.
- Paired v1/v2 protocol excerpts, so a reviewer can inspect the exact change.
- Impact Graph that maps each change to an artefact, accountable role, required action, and controlled rule.
- Explainable risk routing: deterministic scores and reasons are distinct from any future model inference.
- High-risk human-review gate and reviewer dispositions.
- Source-policy-gated MCP adapter layer: an unapproved source/claim pairing is blocked and audited.
- Controlled outbound workflow MCP: turns approved Impact Graph edges into idempotent, owned work items for a local Jira/CTMS/eTMF-style adapter.
- Markdown impact-assessment report export.
- Static browser interface and standard-library HTTP API.
- Runs without a model API key or external service.

## Research assets included

- **Seed benchmark:** six versioned, fully synthetic and rule-aligned cases. It is a regression suite, not an independent test set.
- **Challenge suite:** eight synthetic failure-mode cases for ambiguity, multi-change inputs, unconfigured jurisdiction, evidence gaps, contradictory clauses, and instruction injection.
- **Simulated reviewer workflow:** two role-play annotation layers plus adjudication, clearly marked as non-human evidence.
- **Evaluation protocols:** independent-expert, baseline/ablation, and human-factors study designs ready for a real governed validation study.
- **Paper package:** LaTeX manuscript, references, review criteria, and preprint checklist in [`paper/`](paper/).
- **Governance artifacts:** [model card](docs/MODEL_CARD.md), [threat model](docs/THREAT_MODEL.md), source policy, audit chain, and controlled outbound-workflow boundary.

![AmendBench architecture](docs/architecture.png)

The architecture image above is also available as editable [Mermaid source](docs/architecture.mmd). For a quick product walkthrough, see [RELEASE_NOTES_v0.1.0.md](RELEASE_NOTES_v0.1.0.md).

Run the locally reproducible checks:

```powershell
python -m unittest discover -s tests -v
python -m app.benchmark
python scripts/validate_challenge_schema.py
python scripts/run_simulated_validation.py
```

## Run locally

```powershell
cd outputs/amendbench
python -m pip install -e .
python -m app.main
```

Open `http://127.0.0.1:8000`, click **Load oncology demo**, then **Run impact assessment**.

### Document ingestion and source locations

The document extraction API accepts UTF-8 `.txt`/`.md` by default and returns line-level source locations. To enable `.docx` paragraphs/tables and text-based `.pdf` page locations, install the optional parser dependencies:

```powershell
python -m pip install -e ".[documents]"
```

`POST /api/documents/extract` accepts a filename and base64 content, with a 5 MiB demo limit. Requests are capped at 8 MiB and each protocol version is capped at 1,000,000 characters. The API never accepts server file paths. Scanned PDFs with no text layer are rejected for OCR and human-review processing rather than silently producing unreliable text.

To retain runs across restarts, set a local SQLite path before starting the service:

```powershell
$env:AMENDBENCH_DB_PATH = ".\\data\\amendbench.sqlite3"
python -m app.main
```

The database is suitable for a local demo only. Production use needs managed storage, encryption, authentication, and retention controls.

### Study context and fail-closed routing

`POST /api/assess` requires a `study_context` object for controlled routing, with `jurisdiction`, `study_phase`, and an optional ISO `as_of_date`. Rules are applied only when their scope, approval state, and effective/review dates match. Missing context, missing rules, expired rules, or conflicting rules create a persistent escalation for `clinical_operations_governance` instead of silently treating the change as a no-impact result. Escalations are retained in SQLite and in the exported report. The bundled rules use `global_demo` scopes only; they are not applicable to a real jurisdiction.

## Reproduce the seed benchmark

```powershell
python -m app.benchmark
```

This runs the six fully synthetic `AmendBench v0` cases and reports risk-weighted routing recall plus escalation recall. The current `1.0` results are only smoke-tests of a rule-aligned seed set, not clinical-performance claims. See [`data/benchmark/DATA_CARD.md`](data/benchmark/DATA_CARD.md) and [`docs/EVALUATION.md`](docs/EVALUATION.md).

The project intentionally does **not** claim that simulated reviewer agreement is expert inter-rater reliability, or that its benchmark score proves real-world utility. See [the independent evaluation protocol](paper/INDEPENDENT_EVALUATION_PROTOCOL.md) and [the high-level evidence gap analysis](paper/HIGH_LEVEL_GAP_ANALYSIS.md).

## Run with Docker

```powershell
docker compose up --build
```

The server listens on `0.0.0.0:8000` inside the container and is published at `http://127.0.0.1:8000` by the supplied Compose file.

## Evidence boundary

Each finding is allowed only when both of these exist:

1. a changed protocol excerpt; and
2. a matching, versioned policy rule.

Policy records store their version, source URL, stated scope, and authority class. In a production deployment, these rules would be approved enterprise SOP content with an owner, effective date, and review cycle. The demo's external links are context only; the application never infers a mandatory action directly from a research article or a regulator webpage.

## What this is not

AmendBench is not yet a validated clinical decision system, regulatory submission system, or autonomous multi-agent system. Its current implementation is a governed deterministic baseline designed to make future retrieval and LLM components measurable, constrained, and reviewable.

The optional [Controlled Agent contract](docs/CONTROLLED_AGENT.md) permits a model to propose structured change candidates only after those candidates are grounded against the actual protocol diff. The model cannot create operational actions or approval decisions.

`data/evidence_sources.json` is the source-admission policy. It makes explicit which source types may support which kinds of claims and who owns review. The future MCP layer must read this registry before retrieval, log the source snapshot and retrieval timestamp, and block a source from supporting a claim type it is not approved for.

`app.mcp_gateway.McpGateway` is the executable policy gate for future connectors. It records permitted, blocked, and unavailable source requests. Literature and regulator connectors are deliberately not live in this MVP. A future `literature-mcp` will retrieve PubMed/PMC metadata and annotate a claim as `supports`, `contextualizes`, or `contradicts`; it will not turn a paper into an automatic compliance rule.

`app.workflow_mcp.EnterpriseWorkflowGateway` is a separate controlled outbound boundary. It accepts only Impact Graph edges already created from a controlled rule, creates an idempotency key from the run, change, artefact, and action, and sends the resulting work item only to a registered adapter. `InMemoryWorkSystem` is a local demo substitute; no real enterprise system is contacted by this repository.

## Development roadmap

1. Add durable, per-run evidence-retrieval hashes and production database migrations.
2. Add controlled PubMed and curated FDA/EMA/ICH snapshot adapters with rate limits and retrieval evaluation.
3. Expand the labelled benchmark with independent, blinded clinical-operations annotation.
4. Compare deterministic diff, RAG, and evidence-constrained Agent baselines.
5. Publish code, data-card, model-card, and an arXiv preprint only after reproducible experiments.

## Contributing and citing

Contributions are welcome for policy adapters, public-source connectors, benchmark scenarios, evaluation tooling, documentation, and security hardening. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request; never contribute confidential protocol or participant data.

If you use this repository, please cite [`CITATION.cff`](CITATION.cff), the manuscript source in [`paper/main.tex`](paper/main.tex), and pin the repository release/commit. GitHub can render the citation metadata directly from `CITATION.cff`.

## Safety

- Use only public or synthetic material in the demo.
- Do not upload proprietary protocol, participant, or patient data to a public deployment.
- A missing finding is **not** a compliance clearance.
- A person with the appropriate role remains responsible for review and approval.

## Open-source reference policy

This project may use permissively licensed dependencies and patterns from projects such as ARES, Trust-Eval, Google Healthcare MCP Servers, and AgentProvenance. Before adding copied code or a dependency, record its exact version, license, attribution requirement, and how it is used in `REFERENCES.md`.

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for contribution and data-handling rules, and [`docs/RELEASE_CHECKLIST.md`](docs/RELEASE_CHECKLIST.md) before a public release.
