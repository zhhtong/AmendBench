import unittest

from app.models import (
    ChangeCategory,
    Escalation,
    EvidenceItem,
    Finding,
    ImpactEdge,
    ImpactGraph,
)
from app.report import render_markdown_report
from app.store import AssessmentStore


class ReportTests(unittest.TestCase):
    def test_report_contains_evidence_and_review_status(self) -> None:
        store = AssessmentStore()
        finding = Finding.create(ChangeCategory.eligibility, "high")
        finding.evidence = [
            EvidenceItem("protocol", "protocol-v2", "establishes_change", "Inclusion: ECOG 0-2.", "study_source", "v2"),
            EvidenceItem("policy", "CLN-ELIGIBILITY-001", "requires_review", "Review consent.", "controlled_rule", "1.0"),
        ]
        graph = ImpactGraph(edges=[ImpactEdge("change-1", "informed_consent_form", "clinical_operations", "review_and_update", "CLN-ELIGIBILITY-001")])
        run = store.create_run("old", "new", [finding], impact_graph=graph)
        store.update_disposition(run.id, finding.id, "confirmed")

        report = render_markdown_report(store.get_run(run.id), audit_chain_valid=store.verify_audit_chain(run.id))

        self.assertIn("# AmendBench Impact Assessment", report)
        self.assertIn("confirmed", report)
        self.assertIn("CLN-ELIGIBILITY-001", report)
        self.assertIn("Audit-chain integrity:** Verified", report)
        self.assertIn("## Impact work packages", report)
        self.assertIn("clinical_operations", report)

    def test_report_includes_controlled_rule_escalations(self) -> None:
        store = AssessmentStore()
        escalation = Escalation(
            category=ChangeCategory.dosing,
            prior_excerpt="Dose: 100 mg.",
            current_excerpt="Dose: 150 mg.",
            reason="conflicting_controlled_rules",
        )
        run = store.create_run("old", "new", [], escalations=[escalation])
        store.update_escalation_disposition(run.id, escalation.id, "confirmed")

        report = render_markdown_report(store.get_run(run.id))

        self.assertIn("## Required human escalations", report)
        self.assertIn("conflicting_controlled_rules", report)
        self.assertIn("**Disposition:** confirmed", report)

    def test_report_includes_outbound_delivery_records(self) -> None:
        store = AssessmentStore()
        finding = Finding.create(ChangeCategory.dosing, "high")
        run = store.create_run("old", "new", [finding])
        store.update_disposition(run.id, finding.id, "confirmed")
        store.record_delivery(run.id, {"status": "ok", "target_system": "local_jira", "created_count": 3, "existing_count": 0})

        report = render_markdown_report(store.get_run(run.id))

        self.assertIn("## Downstream delivery", report)
        self.assertIn("local_jira", report)
