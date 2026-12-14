"""The Succession — liveness engine (crypto channel only).

Doctrine: liveness is cryptographic. Heartbeats prove possession of the
principal key at a tiered cadence (F10). Missing tiers escalates suspicion;
only at the top tier does the vault enter SUSPECT, which merely OPENS the
door to the legal channel — it can never itself change the legal record
(the Life-Gap, INV1/INV5). A hibernation proof (signed attestation, F14)
restores liveness whenever no final ruling exists.
"""
from typing import Optional

from .model import Charter


class LivenessEngine:
    def __init__(self, charter: Charter, now: int = 0):
        self.schedule = charter.schedule.tiers
        self.max_tier = len(self.schedule) - 1
        self.last_beat = now
        self.tier = 0
        self.total_beats = 0

    def on_beat(self, now: int) -> None:
        self.last_beat = now
        self.tier = 0
        self.total_beats += 1

    def missed(self, now: int) -> bool:
        interval, grace = self.schedule[self.tier]
        return now - self.last_beat > interval + grace

    def tick(self, now: int) -> Optional[str]:
        """Advance the escalation ladder. Returns:
             None        — nothing to report
             "ESCALATED" — moved up one or more tiers
             "SUSPECT"   — top tier exceeded; vault may enter SUSPECT
        """
        escalated = False
        while self.missed(now) and self.tier < self.max_tier:
            self.tier += 1
            escalated = True
        if self.missed(now) and self.tier == self.max_tier:
            return "SUSPECT"
        return "ESCALATED" if escalated else None

    def silence_days(self, now: int) -> int:
        return now - self.last_beat
