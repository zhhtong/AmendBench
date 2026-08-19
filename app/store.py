from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from threading import RLock
from uuid import uuid4

from app.models import Escalation, Finding, ImpactGraph

ALLOWED_DISPOSITIONS = {"pending", "confirmed", "rejected", "escalated"}


@dataclass
class AssessmentRun:
    id: str
    v1: str
    v2: str
    study_context: dict | None
    created_at: str
    findings: list[dict]
    impact_graph: dict
    escalations: list[dict]
    outbound_deliveries: list[dict]
    audit_events: list[dict]


class AssessmentStore:
    def __init__(self) -> None:
        self._runs: dict[str, AssessmentRun] = {}

    @staticmethod
    def _event(
        action: str,
        actor: str,
        previous_event_hash: str | None,
        before: dict | None = None,
        after: dict | None = None,
    ) -> dict:
        event = {
            "id": str(uuid4()),
            "timestamp": datetime.now(UTC).isoformat(),
            "action": action,
            "actor": actor,
            "before": before,
            "after": after,
            "previous_event_hash": previous_event_hash,
        }
        event["event_hash"] = hashlib.sha256(
            json.dumps(event, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        return event

    def _append_event(
        self,
        run: AssessmentRun,
        action: str,
        actor: str,
        before: dict | None = None,
        after: dict | None = None,
    ) -> None:
        prior_hash = run.audit_events[-1]["event_hash"] if run.audit_events else None
        run.audit_events.append(self._event(action, actor, prior_hash, before, after))

    def create_run(
        self,
        v1: str,
        v2: str,
        findings: list[Finding],
        impact_graph: ImpactGraph | None = None,
        study_context: dict | None = None,
        escalations: list[Escalation] | None = None,
    ) -> AssessmentRun:
        run = AssessmentRun(
            id=str(uuid4()),
            v1=v1,
            v2=v2,
            study_context=study_context,
            created_at=datetime.now(UTC).isoformat(),
            findings=[asdict(finding) | {"disposition": "pending"} for finding in findings],
            impact_graph=asdict(impact_graph or ImpactGraph()),
            escalations=[asdict(escalation) for escalation in escalations or []],
            outbound_deliveries=[],
            audit_events=[],
        )
        self._append_event(
            run,
            "assessment_created",
            "system",
            after={"finding_count": len(run.findings), "escalation_count": len(run.escalations)},
        )
        self._runs[run.id] = run
        return run

    def get_run(self, run_id: str) -> dict:
        run = self._runs[run_id]
        return asdict(run)

    def update_disposition(self, run_id: str, finding_id: str, disposition: str, actor: str = "reviewer") -> dict:
        if disposition not in ALLOWED_DISPOSITIONS:
            raise ValueError(f"Unsupported reviewer disposition: {disposition}")
        run = self._runs[run_id]
        for finding in run.findings:
            if finding["id"] == finding_id:
                before = {"disposition": finding["disposition"]}
                finding["disposition"] = disposition
                self._append_event(
                    run,
                    "finding_disposition_updated",
                    actor,
                    before=before,
                    after={"disposition": disposition, "finding_id": finding_id},
                )
                return finding
        raise KeyError(finding_id)

    def update_escalation_disposition(
        self, run_id: str, escalation_id: str, disposition: str, actor: str = "reviewer"
    ) -> dict:
        if disposition not in ALLOWED_DISPOSITIONS:
            raise ValueError(f"Unsupported reviewer disposition: {disposition}")
        run = self._runs[run_id]
        for escalation in run.escalations:
            if escalation["id"] == escalation_id:
                before = {"disposition": escalation.get("disposition", "pending")}
                escalation["disposition"] = disposition
                self._append_event(
                    run,
                    "escalation_disposition_updated",
                    actor,
                    before=before,
                    after={"disposition": disposition, "escalation_id": escalation_id},
                )
                return escalation
        raise KeyError(escalation_id)

    def ensure_delivery_ready(self, run_id: str) -> None:
        run = self._runs[run_id]
        pending = [item["id"] for item in run.findings if item["disposition"] == "pending"]
        pending += [item["id"] for item in run.escalations if item.get("disposition", "pending") == "pending"]
        if pending:
            raise ValueError("Cannot dispatch work items while pending review items remain.")

    def record_delivery(self, run_id: str, delivery: dict, actor: str = "workflow_gateway") -> None:
        self.ensure_delivery_ready(run_id)
        run = self._runs[run_id]
        run.outbound_deliveries.append(delivery)
        self._append_event(
            run,
            "workflow_delivery_recorded",
            actor,
            after={"target_system": delivery.get("target_system"), "status": delivery.get("status")},
        )

    def verify_audit_chain(self, run_id: str) -> bool:
        prior_hash: str | None = None
        for event in self._runs[run_id].audit_events:
            if event["previous_event_hash"] != prior_hash:
                return False
            signed_event = {key: value for key, value in event.items() if key != "event_hash"}
            expected_hash = hashlib.sha256(
                json.dumps(signed_event, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
            if event["event_hash"] != expected_hash:
                return False
            prior_hash = event["event_hash"]
        return True


class SqliteAssessmentStore(AssessmentStore):
    """A small durable store for local deployments and reproducible demos.

    The full run is stored as canonical JSON so audit entries stay together with
    the protocol versions and findings. Production deployments should add an
    encrypted database, authentication, migrations, and a retention policy.
    """

    def __init__(self, path: Path | str) -> None:
        super().__init__()
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        self._connection = sqlite3.connect(self.path, check_same_thread=False)
        self._connection.execute(
            "CREATE TABLE IF NOT EXISTS assessment_runs (id TEXT PRIMARY KEY, payload TEXT NOT NULL)"
        )
        self._connection.commit()
        for run_id, payload in self._connection.execute("SELECT id, payload FROM assessment_runs"):
            record = json.loads(payload)
            record.setdefault("impact_graph", {"changes": [], "edges": []})
            record.setdefault("study_context", None)
            record.setdefault("escalations", [])
            record.setdefault("outbound_deliveries", [])
            for escalation in record["escalations"]:
                escalation.setdefault("id", str(uuid4()))
                escalation.setdefault("disposition", "pending")
            self._runs[run_id] = AssessmentRun(**record)

    def _persist(self, run: AssessmentRun) -> None:
        payload = json.dumps(asdict(run), sort_keys=True, separators=(",", ":"))
        self._connection.execute(
            "INSERT OR REPLACE INTO assessment_runs (id, payload) VALUES (?, ?)",
            (run.id, payload),
        )
        self._connection.commit()

    def create_run(
        self,
        v1: str,
        v2: str,
        findings: list[Finding],
        impact_graph: ImpactGraph | None = None,
        study_context: dict | None = None,
        escalations: list[Escalation] | None = None,
    ) -> AssessmentRun:
        with self._lock:
            run = super().create_run(v1, v2, findings, impact_graph, study_context, escalations)
            self._persist(run)
            return run

    def update_disposition(self, run_id: str, finding_id: str, disposition: str, actor: str = "reviewer") -> dict:
        with self._lock:
            finding = super().update_disposition(run_id, finding_id, disposition, actor)
            self._persist(self._runs[run_id])
            return finding

    def update_escalation_disposition(
        self, run_id: str, escalation_id: str, disposition: str, actor: str = "reviewer"
    ) -> dict:
        with self._lock:
            escalation = super().update_escalation_disposition(run_id, escalation_id, disposition, actor)
            self._persist(self._runs[run_id])
            return escalation

    def record_delivery(self, run_id: str, delivery: dict, actor: str = "workflow_gateway") -> None:
        with self._lock:
            super().record_delivery(run_id, delivery, actor)
            self._persist(self._runs[run_id])

    def ensure_delivery_ready(self, run_id: str) -> None:
        with self._lock:
            super().ensure_delivery_ready(run_id)

    def close(self) -> None:
        with self._lock:
            self._connection.close()
