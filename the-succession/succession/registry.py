"""Loader and integrity checks for the Gray Area Register.

The register (registry/gray_areas.json) is the protocol's rulebook. The
engine pins its digest at arming time (GA-20), so the register is part of
the protocol state, not just documentation.
"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

REGISTER_PATH = Path(__file__).resolve().parent.parent / "registry" / "gray_areas.json"

VALID_STATUSES = {"BLOCKED", "MITIGATED", "OPEN"}


@dataclass(frozen=True)
class GrayArea:
    ga_id: str
    title: str
    klass: str
    summary: str
    defense_status: str
    defense_mechanism: str
    defense_module: str
    defense_test: str
    provenance: str


class GrayAreaRegister:
    def __init__(self, data: dict, source_bytes: bytes):
        self.version = data["version"]
        self.updated = data["updated"]
        self.provenance_note = data["provenance_note"]
        self.areas = [
            GrayArea(
                ga_id=a["id"],
                title=a["title"],
                klass=a["class"],
                summary=a["summary"],
                defense_status=a["defense"]["status"],
                defense_mechanism=a["defense"]["mechanism"],
                defense_module=a["defense"]["module"],
                defense_test=a["defense"]["test"],
                provenance=a["provenance"],
            )
            for a in data["areas"]
        ]
        self._source_bytes = source_bytes

    @classmethod
    def load(cls, path: Path = REGISTER_PATH) -> "GrayAreaRegister":
        raw = Path(path).read_bytes()
        return cls(json.loads(raw.decode("utf-8")), raw)

    def digest_of(self) -> str:
        return hashlib.sha256(self._source_bytes).hexdigest()

    def by_id(self, ga_id: str) -> GrayArea:
        for area in self.areas:
            if area.ga_id == ga_id:
                return area
        raise KeyError(f"unknown gray area: {ga_id}")

    def ids(self) -> list:
        return [a.ga_id for a in self.areas]

    def counts(self) -> dict:
        out = {"BLOCKED": 0, "MITIGATED": 0, "OPEN": 0}
        for a in self.areas:
            out[a.defense_status] += 1
        return out

    def integrity_report(self) -> list:
        """Structural checks the register makes about itself."""
        problems = []
        ids = self.ids()
        if len(ids) != len(set(ids)):
            problems.append("duplicate gray-area IDs")
        for i, ga in enumerate(ids, start=1):
            if ga != f"GA-{i:02d}":
                problems.append(f"IDs are not contiguous: expected GA-{i:02d}, got {ga}")
        for a in self.areas:
            if a.defense_status not in VALID_STATUSES:
                problems.append(f"{a.ga_id}: invalid status {a.defense_status}")
            if a.provenance not in ("confirmed", "reconstructed"):
                problems.append(f"{a.ga_id}: invalid provenance {a.provenance}")
        return problems
