from __future__ import annotations

import json
import re
from collections.abc import Callable
from urllib.request import urlopen

NCT_ID = re.compile(r"^NCT\d{8}$", re.IGNORECASE)
STUDY_ENDPOINT = "https://clinicaltrials.gov/api/v2/studies/{nct_id}"


def _fetch_json(url: str) -> dict:
    with urlopen(url, timeout=15) as response:  # nosec B310 - fixed public HTTPS endpoint
        return json.load(response)


class ClinicalTrialsConnector:
    """Read public registry metadata; it never derives an operational requirement."""

    def __init__(self, fetch_json: Callable[[str], dict] = _fetch_json) -> None:
        self._fetch_json = fetch_json

    def fetch_study(self, nct_id: str) -> dict:
        normalized_id = nct_id.upper()
        if not NCT_ID.fullmatch(normalized_id):
            raise ValueError("ClinicalTrials.gov study identifiers must use the NCT######## format.")
        payload = self._fetch_json(STUDY_ENDPOINT.format(nct_id=normalized_id))
        protocol = payload.get("protocolSection", {})
        identification = protocol.get("identificationModule", {})
        status = protocol.get("statusModule", {})
        return {
            "source_id": "clinicaltrials_gov",
            "study_id": identification.get("nctId", normalized_id),
            "title": identification.get("briefTitle", "Untitled study"),
            "overall_status": status.get("overallStatus", "UNKNOWN"),
            "relationship": "contextualizes",
            "url": f"https://clinicaltrials.gov/study/{normalized_id}",
        }
