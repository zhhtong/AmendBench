from __future__ import annotations

from app.connectors.clinicaltrials import ClinicalTrialsConnector
from app.mcp_gateway import McpGateway


def register_public_adapters(
    gateway: McpGateway, clinicaltrials: ClinicalTrialsConnector | None = None
) -> None:
    """Register public adapters; source-policy authorisation remains in McpGateway."""
    registry_connector = clinicaltrials or ClinicalTrialsConnector()
    gateway.register("clinicaltrials_gov", lambda nct_id: [registry_connector.fetch_study(nct_id)])
