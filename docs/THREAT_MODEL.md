# Threat model for evidence-aware amendment assessment

## Assets

- Confidential protocol text and study context
- Evidence-source integrity and provenance
- Audit events and reviewer decisions
- Availability and correctness of tool connectors

## Threats

1. Prompt or protocol-text injection that attempts to override policy.
2. Malicious or stale evidence-source content.
3. Unauthorized connector access or data exfiltration.
4. Cross-tenant or cross-study data leakage.
5. Silent rules, prompt, model, or source drift.
6. False confidence caused by a complete-looking report with missing evidence.

## Controls in the reference design

- Treat protocol text as data, not authority over system policy.
- Keep tools behind typed contracts and preserve source metadata.
- Escalate missing evidence and unconfigured context.
- Persist audit events and version identifiers.
- Apply request-size limits and avoid sending secrets to external providers.

## Controls still required before production

Authentication, authorization, tenant isolation, encryption, secret management, connector allow-lists, prompt-injection testing, immutable audit retention, penetration testing, incident response, and formal computerized-system validation.
