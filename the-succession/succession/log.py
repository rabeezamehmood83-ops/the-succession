"""The Succession -- hash-chained succession log (FR-13).

Every protocol event appends here.  Chain rule:
    entry.hash = sha256(prev.hash || canonical(seq, kind, payload, tick, prev))
Verification recomputes the whole chain from the stored payloads, so any
silent rewrite of history is detected -- the property the schism and
register-capture defenses (GA-08, GA-20) rely on.

The clock is a logical tick supplied by the caller (NFR-3): the protocol
never reads a wall clock, so tests and demos are deterministic.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List


class SuccessionLog:
    GENESIS = "0" * 64

    def __init__(self) -> None:
        self._kinds: List[str] = []
        self._payloads: List[Dict[str, Any]] = []
        self._ticks: List[int] = []
        self._prevs: List[str] = []
        self._hashes: List[str] = []

    # ------------------------------------------------------------------
    @staticmethod
    def _hash(kind: str, payload: Dict[str, Any], tick: int, seq: int,
              prev: str) -> str:
        blob = json.dumps(
            {"seq": seq, "kind": kind, "payload": payload, "tick": tick,
             "prev": prev},
            sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(blob).hexdigest()

    def append(self, kind: str, payload: Dict[str, Any], tick: int) -> str:
        """Append an event.  Returns the entry hash."""
        prev = self._hashes[-1] if self._hashes else self.GENESIS
        entry_hash = self._hash(kind, payload, tick,
                                len(self._kinds) + 1, prev)
        self._kinds.append(kind)
        self._payloads.append(dict(payload))
        self._ticks.append(tick)
        self._prevs.append(prev)
        self._hashes.append(entry_hash)
        return entry_hash

    # ------------------------------------------------------------------
    @property
    def entries(self) -> List[Dict[str, Any]]:
        return [
            {"seq": i + 1, "kind": self._kinds[i],
             "payload": self._payloads[i], "tick": self._ticks[i],
             "prev": self._prevs[i], "hash": self._hashes[i]}
            for i in range(len(self._kinds))
        ]

    def head(self) -> str:
        return self._hashes[-1] if self._hashes else self.GENESIS

    def __len__(self) -> int:
        return len(self._kinds)

    # ------------------------------------------------------------------
    def verify(self) -> bool:
        prev = self.GENESIS
        for i in range(len(self._kinds)):
            expected = self._hash(self._kinds[i], self._payloads[i],
                                  self._ticks[i], i + 1, prev)
            if expected != self._hashes[i]:
                return False
            if self._prevs[i] != prev:
                return False
            prev = self._hashes[i]
        return True
