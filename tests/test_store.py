import json
import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from app.main import build_store
from app.models import ChangeCategory, Escalation, Finding, ImpactGraph
from app.store import AssessmentStore, SqliteAssessmentStore


class AssessmentStoreTests(unittest.TestCase):
    def test_disposition_update_is_retained(self) -> None:
        store = AssessmentStore()
        finding = Finding.create(ChangeCategory.eligibility, "high")
        run = store.create_run("v1", "v2", [finding])

        updated = store.update_disposition(run.id, finding.id, "confirmed")

        self.assertEqual(updated["disposition"], "confirmed")
        self.assertEqual(store.get_run(run.id)["findings"][0]["disposition"], "confirmed")

    def test_unknown_review_disposition_is_rejected(self) -> None:
        store = AssessmentStore()
        finding = Finding.create(ChangeCategory.eligibility, "high")
        run = store.create_run("v1", "v2", [finding])

        with self.assertRaises(ValueError):
            store.update_disposition(run.id, finding.id, "approved_without_review")

    def test_sqlite_store_survives_reopen_with_audit_chain(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "assessments.sqlite3"
            finding = Finding.create(ChangeCategory.eligibility, "high")
            first_store = SqliteAssessmentStore(path)
            run = first_store.create_run("v1", "v2", [finding])
            first_store.update_disposition(run.id, finding.id, "confirmed", actor="qa")
            first_store.close()

            reopened_store = SqliteAssessmentStore(path)
            restored = reopened_store.get_run(run.id)

            self.assertEqual(restored["findings"][0]["disposition"], "confirmed")
            self.assertEqual(restored["audit_events"][1]["actor"], "qa")
            self.assertTrue(reopened_store.verify_audit_chain(run.id))
            reopened_store.close()

    def test_server_store_factory_uses_sqlite_when_path_is_supplied(self) -> None:
        with TemporaryDirectory() as directory:
            store = build_store(str(Path(directory) / "server.sqlite3"))

            self.assertIsInstance(store, SqliteAssessmentStore)
            store.close()

    def test_run_retains_impact_graph_payload(self) -> None:
        store = AssessmentStore()
        finding = Finding.create(ChangeCategory.eligibility, "high")
        graph = ImpactGraph()

        run = store.create_run("v1", "v2", [finding], impact_graph=graph)

        self.assertEqual(store.get_run(run.id)["impact_graph"], {"changes": [], "edges": []})

    def test_sqlite_store_retains_escalations_after_reopen(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "assessments.sqlite3"
            escalation = Escalation(
                category=ChangeCategory.dosing,
                prior_excerpt="Dose: 100 mg.",
                current_excerpt="Dose: 150 mg.",
                reason="conflicting_controlled_rules",
            )
            first_store = SqliteAssessmentStore(path)
            run = first_store.create_run("v1", "v2", [], escalations=[escalation])
            first_store.close()

            reopened_store = SqliteAssessmentStore(path)
            restored = reopened_store.get_run(run.id)

            self.assertEqual(restored["escalations"][0]["reason"], "conflicting_controlled_rules")
            self.assertTrue(reopened_store.verify_audit_chain(run.id))
            reopened_store.close()

    def test_escalation_disposition_is_retained_and_audited(self) -> None:
        store = AssessmentStore()
        escalation = Escalation(
            category=ChangeCategory.dosing,
            prior_excerpt="Dose: 100 mg.",
            current_excerpt="Dose: 150 mg.",
            reason="conflicting_controlled_rules",
        )
        run = store.create_run("v1", "v2", [], escalations=[escalation])

        updated = store.update_escalation_disposition(run.id, escalation.id, "confirmed", actor="clinical_ops")

        self.assertEqual(updated["disposition"], "confirmed")
        self.assertEqual(store.get_run(run.id)["audit_events"][-1]["action"], "escalation_disposition_updated")
        self.assertTrue(store.verify_audit_chain(run.id))

    def test_delivery_is_blocked_until_all_review_items_are_dispositioned(self) -> None:
        store = AssessmentStore()
        finding = Finding.create(ChangeCategory.dosing, "high")
        run = store.create_run("v1", "v2", [finding])

        with self.assertRaisesRegex(ValueError, "pending review"):
            store.record_delivery(run.id, {"status": "ok"})

        store.update_disposition(run.id, finding.id, "confirmed")
        store.record_delivery(run.id, {"status": "ok", "target_system": "local_jira"})

        restored = store.get_run(run.id)
        self.assertEqual(restored["outbound_deliveries"][0]["target_system"], "local_jira")
        self.assertEqual(restored["audit_events"][-1]["action"], "workflow_delivery_recorded")

    def test_sqlite_store_loads_legacy_run_without_impact_graph(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.sqlite3"
            legacy_payload = {
                "id": "legacy-run",
                "v1": "old",
                "v2": "new",
                "created_at": "2026-01-01T00:00:00+00:00",
                "findings": [],
                "audit_events": [],
            }
            connection = sqlite3.connect(path)
            connection.execute("CREATE TABLE assessment_runs (id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
            connection.execute("INSERT INTO assessment_runs VALUES (?, ?)", ("legacy-run", json.dumps(legacy_payload)))
            connection.commit()
            connection.close()

            store = SqliteAssessmentStore(path)

            self.assertEqual(store.get_run("legacy-run")["impact_graph"], {"changes": [], "edges": []})
            store.close()
