from __future__ import annotations


def render_markdown_report(run: dict, audit_chain_valid: bool | None = None) -> str:
    lines = [
        "# AmendBench Impact Assessment",
        "",
        f"- **Run ID:** `{run['id']}`",
        f"- **Generated:** {run['created_at']}",
        "- **Decision boundary:** This report supports review; it is not a clinical, legal, or regulatory decision.",
        "",
        "## Findings",
        "",
    ]
    if audit_chain_valid is not None:
        lines.insert(4, f"- **Audit-chain integrity:** {'Verified' if audit_chain_valid else 'Failed verification'}")
    if not run["findings"]:
        lines.append("No findings matched the current controlled policy rules. This is not a compliance clearance.")
    for number, finding in enumerate(run["findings"], start=1):
        lines.extend(
            [
                f"### {number}. {finding['category'].replace('_', ' ').title()} ({finding['risk']} risk)",
                f"- **Impacted artefacts:** {', '.join(finding['impacts']) or 'None mapped'}",
                f"- **Human review required:** {'Yes' if finding['requires_human_review'] else 'No'}",
                f"- **Disposition:** {finding['disposition']}",
                "- **Evidence:**",
                *[
                    f"  - **{item['source_type']} / {item['relationship']}** "
                    f"({item['source_id']}, {item['authority']}, v{item['version']}, "
                    f"applicability {item['applicability_score']:.2f}): {item['excerpt']}"
                    + (f" [source]({item['url']})" if item.get("url") else "")
                    for item in finding["evidence"]
                ],
                "",
            ]
        )
    lines.extend(["## Impact work packages", "", "| Artefact | Owner | Required action | Rule |", "| --- | --- | --- | --- |"])
    for edge in run.get("impact_graph", {}).get("edges", []):
        lines.append(
            f"| {edge['artefact']} | {edge['owner_role']} | {edge['required_action']} | {edge['evidence_rule_id']} |"
        )
    if not run.get("impact_graph", {}).get("edges", []):
        lines.append("| None | None | No controlled-rule action mapped | None |")
    lines.extend(["", "## Required human escalations", ""])
    escalations = run.get("escalations", [])
    if not escalations:
        lines.append("No controlled-rule escalations were recorded for this run.")
    for escalation in escalations:
        lines.extend(
            [
                f"### {escalation['category'].replace('_', ' ').title()}",
                f"- **Reason:** `{escalation['reason']}`",
                f"- **Owner:** {escalation['owner_role']}",
                f"- **Disposition:** {escalation.get('disposition', 'pending')}",
                f"- **Prior excerpt:** {escalation['prior_excerpt']}",
                f"- **Current excerpt:** {escalation['current_excerpt']}",
                "",
            ]
        )
    lines.extend(["## Downstream delivery", ""])
    deliveries = run.get("outbound_deliveries", [])
    if not deliveries:
        lines.append("No downstream work-item delivery has been recorded for this run.")
    for delivery in deliveries:
        lines.append(
            f"- **{delivery.get('target_system', 'unknown target')}** — status `{delivery.get('status', 'unknown')}`; "
            f"created {delivery.get('created_count', 0)}, already present {delivery.get('existing_count', 0)}."
        )
    lines.append("")
    lines.extend(["## Audit trail", ""])
    for event in run["audit_events"]:
        lines.append(f"- `{event['timestamp']}` — **{event['action']}** by `{event['actor']}`")
    return "\n".join(lines)
