import unittest

from app.models import ChangeCategory, Finding
from app.store import AssessmentStore


class AuditTests(unittest.TestCase):
    def test_create_and_disposition_update_append_audit_events(self) -> None:
        store = AssessmentStore()
        finding = Finding.create(ChangeCategory.eligibility, "high")
        run = store.create_run("v1", "v2", [finding])
        store.update_disposition(run.id, finding.id, "confirmed", actor="clinical_reviewer")

        events = store.get_run(run.id)["audit_events"]
        self.assertEqual([event["action"] for event in events], ["assessment_created", "finding_disposition_updated"])
        self.assertEqual(events[1]["actor"], "clinical_reviewer")
        self.assertEqual(events[1]["after"]["disposition"], "confirmed")
        self.assertIsNone(events[0]["previous_event_hash"])
        self.assertEqual(events[1]["previous_event_hash"], events[0]["event_hash"])
        self.assertTrue(store.verify_audit_chain(run.id))
