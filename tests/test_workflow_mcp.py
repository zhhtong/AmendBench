import unittest

from app.models import ImpactEdge
from app.workflow_mcp import EnterpriseWorkflowGateway, InMemoryWorkSystem


class EnterpriseWorkflowGatewayTests(unittest.TestCase):
    def test_dispatches_each_impact_edge_as_an_idempotent_owned_work_item(self) -> None:
        system = InMemoryWorkSystem()
        gateway = EnterpriseWorkflowGateway({"jira": system})
        edge = ImpactEdge(
            change_id="change-1",
            artefact="pharmacy_manual",
            owner_role="pharmacy",
            required_action="review_and_update",
            evidence_rule_id="CLN-DOSING-001",
        )

        first = gateway.dispatch("run-1", [edge], target_system="jira", actor="impact-router")
        second = gateway.dispatch("run-1", [edge], target_system="jira", actor="impact-router")

        self.assertEqual(first["status"], "ok")
        self.assertEqual(first["created_count"], 1)
        self.assertEqual(second["created_count"], 0)
        self.assertEqual(second["existing_count"], 1)
        item = system.items[0]
        self.assertEqual(item["owner_role"], "pharmacy")
        self.assertEqual(item["idempotency_key"], "run-1:change-1:pharmacy_manual:review_and_update")
        self.assertEqual(gateway.audit_events[-1]["action"], "work_item_dispatch_succeeded")

    def test_blocks_unknown_target_without_attempting_delivery(self) -> None:
        gateway = EnterpriseWorkflowGateway({})
        edge = ImpactEdge("change-1", "site_training", "site_management", "assess_training_impact", "CLN-DOSING-001")

        response = gateway.dispatch("run-1", [edge], target_system="ctms")

        self.assertEqual(response["status"], "blocked")
        self.assertEqual(gateway.audit_events[-1]["action"], "work_item_dispatch_blocked")
