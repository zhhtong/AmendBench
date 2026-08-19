import base64
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app.main import MAX_PROTOCOL_TEXT_CHARS, AmendBenchHandler


class HttpRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), AmendBenchHandler)
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def test_assessment_api_returns_traceable_high_risk_finding(self) -> None:
        request = Request(
            f"{self.base_url}/api/assess",
            data=json.dumps({"v1": "Inclusion: ECOG 0-1.", "v2": "Inclusion: ECOG 0-2.", "study_context": {"jurisdiction": "global_demo", "study_phase": "phase_2"}}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urlopen(request) as response:
            body = json.load(response)

        self.assertEqual(response.status, 200)
        self.assertTrue(body["findings"][0]["requires_human_review"])
        self.assertEqual(body["findings"][0]["evidence"][0]["source_id"], "protocol-v1")
        self.assertEqual(body["impact_graph"]["edges"][0]["required_action"], "review_and_update")
        self.assertIn("risk_reasons", body["impact_graph"]["changes"][0])

    def test_document_extract_api_returns_line_locations(self) -> None:
        request = Request(
            f"{self.base_url}/api/documents/extract",
            data=json.dumps(
                {"filename": "protocol.txt", "content_base64": base64.b64encode(b"Dose: 100 mg once daily.").decode()}
            ).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urlopen(request) as response:
            body = json.load(response)

        self.assertEqual(response.status, 200)
        self.assertEqual(body["fragments"][0]["location"], "line:1")

    def test_document_extract_api_rejects_invalid_base64(self) -> None:
        request = Request(
            f"{self.base_url}/api/documents/extract",
            data=json.dumps({"filename": "protocol.txt", "content_base64": "%%%"}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with self.assertRaises(HTTPError) as error:
            urlopen(request)

        self.assertEqual(error.exception.code, 400)

    def test_document_extract_api_rejects_malformed_json(self) -> None:
        request = Request(
            f"{self.base_url}/api/documents/extract",
            data=b"not-json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with self.assertRaises(HTTPError) as error:
            urlopen(request)

        self.assertEqual(error.exception.code, 400)

    def test_web_ui_exposes_optional_study_context_controls(self) -> None:
        with urlopen(f"{self.base_url}/") as response:
            page = response.read().decode()
        with urlopen(f"{self.base_url}/app.js") as response:
            script = response.read().decode()

        self.assertIn('id="jurisdiction"', page)
        self.assertIn('id="study-phase"', page)
        self.assertIn('/escalations/', script)
        self.assertIn('/dispatch', script)

    def test_assessment_api_escalates_when_study_context_has_no_applicable_rule(self) -> None:
        request = Request(
            f"{self.base_url}/api/assess",
            data=json.dumps(
                {
                    "v1": "Dose: 100 mg once daily.",
                    "v2": "Dose: 150 mg once daily.",
                    "study_context": {"jurisdiction": "US", "study_phase": "phase_3"},
                }
            ).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urlopen(request) as response:
            body = json.load(response)

        self.assertEqual(body["study_context"]["jurisdiction"], "US")
        self.assertEqual(body["escalations"][0]["reason"], "no_rule_applicable_to_study_context")

    def test_assessment_api_requires_context_for_controlled_routing(self) -> None:
        request = Request(
            f"{self.base_url}/api/assess",
            data=json.dumps({"v1": "Dose: 100 mg once daily.", "v2": "Dose: 150 mg once daily."}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urlopen(request) as response:
            body = json.load(response)

        self.assertEqual(body["findings"], [])
        self.assertEqual(body["escalations"][0]["reason"], "study_context_required_for_controlled_routing")

        review = Request(
            f"{self.base_url}/api/runs/{body['id']}/escalations/{body['escalations'][0]['id']}",
            data=json.dumps({"disposition": "confirmed", "actor": "clinical_ops"}).encode(),
            headers={"Content-Type": "application/json"},
            method="PATCH",
        )
        with urlopen(review) as response:
            updated = json.load(response)

        self.assertEqual(updated["disposition"], "confirmed")

    def test_workflow_dispatch_requires_review_then_creates_idempotent_demo_tasks(self) -> None:
        assessment = Request(
            f"{self.base_url}/api/assess",
            data=json.dumps(
                {
                    "v1": "Dose: 100 mg once daily.",
                    "v2": "Dose: 150 mg once daily.",
                    "study_context": {"jurisdiction": "global_demo", "study_phase": "phase_2"},
                }
            ).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(assessment) as response:
            run = json.load(response)

        dispatch = Request(f"{self.base_url}/api/runs/{run['id']}/dispatch", data=b"{}", headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(HTTPError) as error:
            urlopen(dispatch)
        self.assertEqual(error.exception.code, 400)

        review = Request(
            f"{self.base_url}/api/runs/{run['id']}/findings/{run['findings'][0]['id']}",
            data=json.dumps({"disposition": "confirmed"}).encode(),
            headers={"Content-Type": "application/json"},
            method="PATCH",
        )
        with urlopen(review):
            pass
        with urlopen(dispatch) as response:
            delivered = json.load(response)
        with urlopen(dispatch) as response:
            repeated = json.load(response)

        self.assertEqual(delivered["status"], "ok")
        self.assertEqual(delivered["created_count"], 3)
        self.assertEqual(repeated["existing_count"], 3)

    def test_assessment_api_rejects_oversized_protocol_text(self) -> None:
        request = Request(
            f"{self.base_url}/api/assess",
            data=json.dumps(
                {
                    "v1": "Dose: 100 mg once daily.",
                    "v2": "x" * (MAX_PROTOCOL_TEXT_CHARS + 1),
                    "study_context": {"jurisdiction": "global_demo", "study_phase": "phase_2"},
                }
            ).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with self.assertRaises(HTTPError) as error:
            urlopen(request)

        self.assertEqual(error.exception.code, 400)
