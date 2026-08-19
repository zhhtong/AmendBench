from __future__ import annotations

import base64
import json
import os
from dataclasses import asdict
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from app.assessment import assess_with_graph
from app.context import StudyContext
from app.documents import DocumentIngestionError, extract_document
from app.models import ImpactEdge
from app.report import render_markdown_report
from app.store import AssessmentStore, SqliteAssessmentStore
from app.workflow_mcp import EnterpriseWorkflowGateway, InMemoryWorkSystem

STATIC_DIR = Path(__file__).parent / "static"
MAX_DOCUMENT_BYTES = 5 * 1024 * 1024
MAX_REQUEST_BYTES = 8 * 1024 * 1024
MAX_PROTOCOL_TEXT_CHARS = 1_000_000


def build_store(database_path: str | None = None) -> AssessmentStore:
    """Build the local default store or an opt-in SQLite-backed store."""
    resolved_path = database_path if database_path is not None else os.getenv("AMENDBENCH_DB_PATH")
    return SqliteAssessmentStore(resolved_path) if resolved_path else AssessmentStore()


STORE = build_store()
WORKFLOW_GATEWAY = EnterpriseWorkflowGateway({"local_jira": InMemoryWorkSystem()})


class AmendBenchHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def _json(self, status: HTTPStatus, body: dict) -> None:
        payload = json.dumps(body, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _read_body(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as error:
            raise ValueError("Content-Length must be a valid integer.") from error
        if length < 0 or length > MAX_REQUEST_BYTES:
            raise ValueError("Request exceeds the 8 MiB demo limit.")
        return json.loads(self.rfile.read(length) or b"{}")

    def do_POST(self) -> None:
        if self.path == "/api/documents/extract":
            try:
                body = self._read_body()
                encoded_content = body["content_base64"]
                if len(encoded_content) > (MAX_DOCUMENT_BYTES * 4 // 3) + 4:
                    raise ValueError("Document exceeds the 5 MiB demo upload limit.")
                content = base64.b64decode(encoded_content, validate=True)
                if len(content) > MAX_DOCUMENT_BYTES:
                    raise ValueError("Document exceeds the 5 MiB demo upload limit.")
                extracted = extract_document(body["filename"], content)
                self._json(HTTPStatus.OK, asdict(extracted))
            except (KeyError, ValueError, DocumentIngestionError) as error:
                self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        if self.path != "/api/assess":
            parts = urlparse(self.path).path.strip("/").split("/")
            if len(parts) == 4 and parts[:2] == ["api", "runs"] and parts[3] == "dispatch":
                try:
                    body = self._read_body()
                    run_id = parts[2]
                    STORE.ensure_delivery_ready(run_id)
                    run = STORE.get_run(run_id)
                    edges = [ImpactEdge(**edge) for edge in run["impact_graph"]["edges"]]
                    delivery = WORKFLOW_GATEWAY.dispatch(
                        run_id, edges, target_system=body.get("target_system", "local_jira"), actor="web_reviewer"
                    )
                    if delivery["status"] == "ok":
                        STORE.record_delivery(run_id, delivery)
                    self._json(HTTPStatus.OK, delivery)
                except (KeyError, ValueError, json.JSONDecodeError) as error:
                    self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
                return
            self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return
        try:
            body = self._read_body()
            v1, v2 = body["v1"].strip(), body["v2"].strip()
            if not v1 or not v2:
                raise ValueError("Both protocol versions are required.")
            if len(v1) > MAX_PROTOCOL_TEXT_CHARS or len(v2) > MAX_PROTOCOL_TEXT_CHARS:
                raise ValueError("Each protocol version must be 1,000,000 characters or fewer.")
            study_context = StudyContext(**body["study_context"]) if body.get("study_context") else None
            result = assess_with_graph(v1, v2, study_context)
            run = STORE.create_run(
                v1,
                v2,
                result.findings,
                impact_graph=result.impact_graph,
                study_context=asdict(study_context) if study_context else None,
                escalations=result.escalations,
            )
            self._json(HTTPStatus.OK, STORE.get_run(run.id))
        except (KeyError, ValueError, json.JSONDecodeError) as error:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})

    def do_PATCH(self) -> None:
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) != 5 or parts[:2] != ["api", "runs"] or parts[3] not in {"findings", "escalations"}:
            self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return
        try:
            body = self._read_body()
            if parts[3] == "findings":
                updated = STORE.update_disposition(
                    parts[2], parts[4], body["disposition"], actor=body.get("actor", "web_reviewer")
                )
            else:
                updated = STORE.update_escalation_disposition(
                    parts[2], parts[4], body["disposition"], actor=body.get("actor", "web_reviewer")
                )
            self._json(HTTPStatus.OK, updated)
        except ValueError as error:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
        except (KeyError, json.JSONDecodeError) as error:
            self._json(HTTPStatus.NOT_FOUND, {"error": str(error)})

    def do_GET(self) -> None:
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) == 4 and parts[:2] == ["api", "runs"] and parts[3] == "report":
            try:
                report = render_markdown_report(
                    STORE.get_run(parts[2]), audit_chain_valid=STORE.verify_audit_chain(parts[2])
                ).encode()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                self.send_header("Content-Disposition", "attachment; filename=amendbench-report.md")
                self.send_header("Content-Length", str(len(report)))
                self.end_headers()
                self.wfile.write(report)
            except KeyError:
                self._json(HTTPStatus.NOT_FOUND, {"error": "run not found"})
            return
        if len(parts) >= 3 and parts[:2] == ["api", "runs"]:
            try:
                self._json(HTTPStatus.OK, STORE.get_run(parts[2]))
            except KeyError:
                self._json(HTTPStatus.NOT_FOUND, {"error": "run not found"})
            return
        super().do_GET()


def serve(port: int = 8000, host: str = "0.0.0.0") -> None:
    server = ThreadingHTTPServer((host, port), AmendBenchHandler)
    print(f"AmendBench running on {host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    serve()
