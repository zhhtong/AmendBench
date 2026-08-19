import unittest

from app.connectors.clinicaltrials import ClinicalTrialsConnector


class ClinicalTrialsConnectorTests(unittest.TestCase):
    def test_fetch_study_normalises_public_metadata(self) -> None:
        payload = {
            "protocolSection": {
                "identificationModule": {"nctId": "NCT01234567", "briefTitle": "Synthetic study"},
                "statusModule": {"overallStatus": "RECRUITING"},
            }
        }
        connector = ClinicalTrialsConnector(fetch_json=lambda url: payload)

        item = connector.fetch_study("NCT01234567")

        self.assertEqual(item["source_id"], "clinicaltrials_gov")
        self.assertEqual(item["study_id"], "NCT01234567")
        self.assertEqual(item["title"], "Synthetic study")
        self.assertEqual(item["relationship"], "contextualizes")

    def test_fetch_study_rejects_non_nct_identifier(self) -> None:
        connector = ClinicalTrialsConnector(fetch_json=lambda url: {})

        with self.assertRaises(ValueError):
            connector.fetch_study("protocol-123")
