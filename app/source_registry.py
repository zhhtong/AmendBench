from __future__ import annotations

import json
from pathlib import Path

REGISTRY_PATH = Path(__file__).resolve().parent.parent / "data" / "evidence_sources.json"


class SourceRegistry:
    def __init__(self, sources: list[dict]) -> None:
        self._sources = {source["id"]: source for source in sources}

    @classmethod
    def load_default(cls) -> SourceRegistry:
        with REGISTRY_PATH.open(encoding="utf-8") as handle:
            return cls(json.load(handle)["sources"])

    def allows(self, source_id: str, claim_type: str) -> bool:
        source = self._sources.get(source_id)
        return source is not None and claim_type in source["allowed_claims"]

    def review_owner(self, source_id: str) -> str:
        return self._sources[source_id]["review_owner"]
