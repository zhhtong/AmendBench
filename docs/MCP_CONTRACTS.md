# MCP evidence contracts

AmendBench treats an MCP server as a controlled evidence connector, not as a general web browser.

## Required tools

| Server | Tool | Allowed output | Gate |
| --- | --- | --- | --- |
| `clinicaltrials-mcp` | `get_study` | Public registry metadata and document references | `clinicaltrials_gov` permits study context only |
| `literature-mcp` | `search_pubmed` | PMID, DOI, abstract, publication date, open-access URL | `pubmed_pmc` permits scientific context only |
| `regulatory-mcp` | `get_snapshot` | Curated, versioned authority document excerpt | Human-owned curation and source version required |
| `enterprise-policy-mcp` | `get_effective_rule` | Approved SOP rule and effective version | Authenticated, read-only, role-limited production access |
| `enterprise-workflow-mcp` | `create_work_item` | Owned downstream task created from an Impact Graph edge | Idempotency key, schema validation, role-limited write access |

## Invocation rules

1. `app.mcp_gateway.McpGateway` checks `data/evidence_sources.json` before each request.
2. The tool receives the requested claim type, source identifier, retrieval timestamp, and run ID.
3. Returned evidence must include a resolvable source ID, immutable excerpt, version/date, and relationship type.
4. A literature result may contextualize or contradict a risk claim; it cannot by itself require a compliance action.
5. All tool calls are appended to the gateway audit trail before an Agent can use them. Result hashes and durable, run-level audit persistence remain production work.

## Out of scope for the MVP

No live connector is enabled until rate limits, terms of use, source snapshots, response schemas, and evaluation cases are documented. The local source registry is the executable first guardrail.

## Outbound workflow boundary

Evidence retrieval and operational write actions are separate boundaries. `app.workflow_mcp.EnterpriseWorkflowGateway` accepts only an `ImpactEdge` emitted by a controlled rule. It derives the work-item fields (`run_id`, `change_id`, artefact, accountable role, required action, evidence rule ID) and an idempotency key. The included `InMemoryWorkSystem` demonstrates repeat-safe creation only. A production Jira/CTMS/eTMF connector must add authentication, authorisation, durable run-level delivery audit, retry policy, reconciliation, and human approval before external delivery.

## Implemented public adapter

`app.connectors.clinicaltrials.ClinicalTrialsConnector` is a read-only adapter for the ClinicalTrials.gov v2 study endpoint. It validates an `NCT########` identifier and returns only normalised public registry metadata with the relationship `contextualizes`. `app.connectors.registry.register_public_adapters` wires it through `McpGateway`; the call requires the claim type `public_protocol_context` or another registry-authorised context claim and cannot support compliance determination.
