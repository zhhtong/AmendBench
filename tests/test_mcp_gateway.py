import unittest

from app.connectors.clinicaltrials import ClinicalTrialsConnector
from app.connectors.registry import register_public_adapters
from app.mcp_gateway import McpGateway


class McpGatewayTests(unittest.TestCase):
    def test_disallowed_claim_is_blocked_and_audited(self) -> None:
        gateway = McpGateway()

        response = gateway.request(
            source_id="pubmed_pmc",
            claim_type="compliance_determination",
            query="Does this amendment require approval?",
            actor="impact-agent",
        )

        self.assertEqual(response["status"], "blocked")
        self.assertEqual(gateway.audit_events[0]["action"], "evidence_request_blocked")
        self.assertEqual(gateway.audit_events[0]["actor"], "impact-agent")

    def test_allowed_context_request_is_delegated_to_registered_handler(self) -> None:
        gateway = McpGateway()
        gateway.register("pubmed_pmc", lambda query: [{"title": query, "kind": "context"}])

        response = gateway.request(
            source_id="pubmed_pmc",
            claim_type="scientific_context",
            query="checkpoint inhibitor safety",
        )

        self.assertEqual(response["status"], "ok")
        self.assertEqual(response["items"][0]["kind"], "context")

    def test_public_adapter_registration_preserves_source_claim_gate(self) -> None:
        connector = ClinicalTrialsConnector(
            fetch_json=lambda url: {
                "protocolSection": {"identificationModule": {"nctId": "NCT01234567", "briefTitle": "Study"}}
            }
        )
        gateway = McpGateway()
        register_public_adapters(gateway, clinicaltrials=connector)

        allowed = gateway.request("clinicaltrials_gov", "public_protocol_context", "NCT01234567")
        blocked = gateway.request("clinicaltrials_gov", "compliance_determination", "NCT01234567")

        self.assertEqual(allowed["status"], "ok")
        self.assertEqual(allowed["items"][0]["study_id"], "NCT01234567")
        self.assertEqual(blocked["status"], "blocked")

    def test_adapter_failure_is_audited_and_escalated_without_leaking_error_details(self) -> None:
        gateway = McpGateway()
        gateway.register("pubmed_pmc", lambda query: (_ for _ in ()).throw(RuntimeError("credential=secret")))

        response = gateway.request("pubmed_pmc", "scientific_context", "safety evidence", actor="evidence-agent")

        self.assertEqual(response["status"], "unavailable")
        self.assertTrue(response["requires_human_review"])
        self.assertNotIn("secret", response["reason"])
        self.assertEqual(gateway.audit_events[0]["action"], "evidence_request_failed")
