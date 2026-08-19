"""Controlled outbound work-item dispatch for local enterprise-system demos.

This is deliberately separate from evidence MCP: it converts already-approved
Impact Graph edges into owned tasks, but it never invents an operational action.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Protocol
from uuid import uuid4

from app.models import ImpactEdge


class WorkSystem(Protocol):
    def create_work_item(self, item: dict) -> tuple[dict, bool]: ...


class InMemoryWorkSystem:
    """A local Jira/CTMS/eTMF stand-in with idempotency semantics."""

    def __init__(self) -> None:
        self.items: list[dict] = []

    def create_work_item(self, item: dict) -> tuple[dict, bool]:
        existing = next((entry for entry in self.items if entry["idempotency_key"] == item["idempotency_key"]), None)
        if existing is not None:
            return existing, False
        created = item | {"external_id": f"LOCAL-{uuid4()}", "status": "open"}
        self.items.append(created)
        return created, True


class EnterpriseWorkflowGateway:
    """Validates and dispatches Impact Graph work items to approved target adapters."""

    def __init__(self, systems: dict[str, WorkSystem]) -> None:
        self.systems = systems
        self.audit_events: list[dict] = []

    def dispatch(
        self, run_id: str, edges: list[ImpactEdge], target_system: str, actor: str = "system"
    ) -> dict:
        event = {"timestamp": datetime.now(UTC).isoformat(), "run_id": run_id, "target_system": target_system, "actor": actor}
        system = self.systems.get(target_system)
        if system is None:
            self.audit_events.append(event | {"action": "work_item_dispatch_blocked", "reason": "unapproved_target"})
            return {"status": "blocked", "reason": "No approved work-system adapter is configured for this target."}

        created: list[dict] = []
        existing: list[dict] = []
        try:
            for edge in edges:
                item = {
                    "run_id": run_id,
                    "change_id": edge.change_id,
                    "artefact": edge.artefact,
                    "owner_role": edge.owner_role,
                    "required_action": edge.required_action,
                    "evidence_rule_id": edge.evidence_rule_id,
                    "idempotency_key": f"{run_id}:{edge.change_id}:{edge.artefact}:{edge.required_action}",
                }
                delivered, was_created = system.create_work_item(item)
                (created if was_created else existing).append(delivered)
        except Exception:  # noqa: BLE001 - external work-system failures must not leak through the boundary.
            self.audit_events.append(event | {"action": "work_item_dispatch_failed"})
            return {"status": "unavailable", "reason": "Work-system delivery failed; retain the work package for human follow-up."}

        self.audit_events.append(
            event | {"action": "work_item_dispatch_succeeded", "created_count": len(created), "existing_count": len(existing)}
        )
        return {"status": "ok", "created_count": len(created), "existing_count": len(existing), "items": created + existing}
