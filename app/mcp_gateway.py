from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

from app.source_registry import SourceRegistry

EvidenceHandler = Callable[[str], list[dict]]


class McpGateway:
    """A policy gate between agent tools and evidence-source MCP adapters.

    The gateway deliberately does not let a connector decide whether a source can
    support a claim. That decision is made by the controlled source registry and
    every request is recorded for later inspection.
    """

    def __init__(self, registry: SourceRegistry | None = None) -> None:
        self.registry = registry or SourceRegistry.load_default()
        self.handlers: dict[str, EvidenceHandler] = {}
        self.audit_events: list[dict] = []

    def register(self, source_id: str, handler: EvidenceHandler) -> None:
        self.handlers[source_id] = handler

    def request(
        self,
        source_id: str,
        claim_type: str,
        query: str,
        actor: str = "system",
    ) -> dict:
        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "actor": actor,
            "source_id": source_id,
            "claim_type": claim_type,
        }
        if not self.registry.allows(source_id, claim_type):
            self.audit_events.append(event | {"action": "evidence_request_blocked"})
            return {
                "status": "blocked",
                "reason": "Source is not approved for this claim type.",
                "review_owner": self.registry.review_owner(source_id),
            }

        handler = self.handlers.get(source_id)
        if handler is None:
            self.audit_events.append(event | {"action": "evidence_request_unavailable"})
            return {
                "status": "unavailable",
                "reason": "No MCP adapter is configured for this source.",
                "review_owner": self.registry.review_owner(source_id),
            }

        try:
            items = handler(query)
        except Exception:  # noqa: BLE001 - third-party connector failures must fail closed.
            self.audit_events.append(event | {"action": "evidence_request_failed"})
            return {
                "status": "unavailable",
                "reason": "Evidence source request failed; route this claim to the listed reviewer.",
                "review_owner": self.registry.review_owner(source_id),
                "requires_human_review": True,
            }
        self.audit_events.append(event | {"action": "evidence_request_succeeded", "item_count": len(items)})
        return {"status": "ok", "items": items, "review_owner": self.registry.review_owner(source_id)}
