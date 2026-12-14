"""The Succession -- the judicial layer, pillars I, III and IV.

- Pillar I  `StandingRegistry`: who may challenge (GA-01).
- Pillar III `AdversarialCourt`: one pinned venue, bonds, multi-source
  evidence (GA-02, GA-21).  Deliberately NOT a contract: argument
  quality and evidence weight are off-chain facts; the log pins their
  outcomes, not their content.
- Pillar IV `EmergencyVeto`: emergency powers with a mandatory, capped,
  self-voiding sunset (GA-09, GA-10).
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

from .errors import (EmergencyError, EvidenceError, JurisdictionError,
                     StandingError)
from .keys import Principal


class StandingRegistry:
    """Pillar I.  Standing is granted, audited, revocable - never
    assumed.  A positive bond deters vexatious filings while keeping
    the door open to public-interest fiduciaries (GA-01)."""

    def __init__(self, log=None) -> None:
        self._parties: Dict[str, Dict[str, Any]] = {}
        self._log = log

    def register(self, party_id: str, principal: Principal,
                 kind: str = "public-fiduciary", bond: int = 0) -> None:
        if bond <= 0:
            raise StandingError(
                f"party '{party_id}' must post a positive bond to hold "
                f"standing (GA-01)", ga_id="GA-01")
        self._parties[party_id] = {
            "principal": principal,
            "kind": kind,
            "bond": bond,
        }
        if self._log is not None:
            self._log.append("standing-granted",
                             {"party": party_id, "kind": kind,
                              "bond": bond}, 0)

    def unregister(self, party_id: str) -> None:
        self._parties.pop(party_id, None)
        if self._log is not None:
            self._log.append("standing-revoked", {"party": party_id}, 0)

    def is_registered(self, party_id: str) -> bool:
        return party_id in self._parties

    def party_of(self, party_id: str) -> Optional[Principal]:
        rec = self._parties.get(party_id)
        return rec["principal"] if rec else None

    def bond_of(self, party_id: str) -> int:
        rec = self._parties.get(party_id)
        return rec["bond"] if rec else 0


class AdversarialCourt:
    """Pillar III.  One pinned venue for the court's whole life (GA-02);
    every challenge needs standing, a bond, and at least two independent
    evidence sources (GA-21)."""

    def __init__(self, standing: StandingRegistry, venue: str,
                 log=None, min_bond: int = 1,
                 min_evidence_sources: int = 2) -> None:
        self.standing = standing
        self.venue = venue  # pinned for the lifetime of the court
        self.min_bond = min_bond
        self.min_evidence_sources = min_evidence_sources
        self._log = log
        self.cases: List[Dict[str, Any]] = []

    def file_challenge(self, party_id: str, reason: str, bond: int,
                       evidence_sources: Iterable[str],
                       tick: int) -> Dict[str, Any]:
        if not self.standing.is_registered(party_id):
            raise StandingError(
                f"party '{party_id}' has no registered standing (GA-01)",
                ga_id="GA-01")
        if bond < self.min_bond:
            raise StandingError(
                f"challenge bond {bond} below minimum {self.min_bond} "
                f"(GA-01)", ga_id="GA-01")
        if self.standing.bond_of(party_id) < bond:
            raise StandingError(
                f"challenge bond {bond} exceeds '{party_id}' posted "
                f"standing bond (GA-01)", ga_id="GA-01")
        sources = list(dict.fromkeys(evidence_sources))
        if len(sources) < self.min_evidence_sources:
            raise EvidenceError(
                f"challenge carries {len(sources)} evidence source(s); "
                f"single-source input is rejected as poisonable "
                f"(GA-21)", ga_id="GA-21")
        case = {
            "id": len(self.cases) + 1,
            "party": party_id,
            "venue": self.venue,
            "reason": reason,
            "bond": bond,
            "evidence_sources": sources,
            "tick": tick,
        }
        self.cases.append(case)
        if self._log is not None:
            self._log.append("challenge-filed",
                             {"party": party_id, "venue": self.venue,
                              "sources": sources}, tick)
        return case


class EmergencyVeto:
    """Pillar IV.  Expiry is mandatory at invocation, the horizon is
    capped, the veto voids itself on sunset, and ordinary effect is
    suspended while it stands (GA-10)."""

    MAX_HORIZON = 10  # logical ticks

    def __init__(self, log=None) -> None:
        self._current: Optional[Dict[str, Any]] = None
        self._log = log

    def invoke(self, actor: str, reason: str, expires_at: Optional[int],
               now: int) -> Dict[str, Any]:
        if expires_at is None:
            raise EmergencyError(
                "emergency powers require a mandatory expiry at "
                "invocation; an open-ended veto is a permanent power "
                "wearing a costume (GA-10)", ga_id="GA-10")
        if expires_at <= now:
            raise EmergencyError("emergency expiry is in the past",
                                 ga_id="GA-10")
        if expires_at - now > self.MAX_HORIZON:
            raise EmergencyError(
                f"emergency horizon {expires_at - now} exceeds the cap "
                f"of {self.MAX_HORIZON} ticks (GA-10)", ga_id="GA-10")
        self._current = {
            "actor": actor,
            "reason": reason,
            "expiry": expires_at,
            "invoked_at": now,
            "reviewed": False,
        }
        if self._log is not None:
            self._log.append("emergency-invoked",
                             {"actor": actor, "reason": reason,
                              "expiry": expires_at}, now)
        return dict(self._current)

    def mark_reviewed(self, now: int) -> None:
        if self._current is not None:
            self._current["reviewed"] = True
            if self._log is not None:
                self._log.append("emergency-reviewed",
                                 {"actor": self._current["actor"]}, now)

    def active(self, now: int) -> bool:
        return (self._current is not None
                and now < self._current["expiry"])

    def expired_unreviewed(self, now: int) -> bool:
        """True when the veto lapsed without review: the seizure
        auto-reverts (GA-09)."""
        return (self._current is not None
                and now >= self._current["expiry"]
                and not self._current["reviewed"])

    def void(self, now: int) -> None:
        if self._current is not None:
            if self._log is not None:
                self._log.append("emergency-voided",
                                 {"actor": self._current["actor"],
                                  "reviewed":
                                  self._current["reviewed"]}, now)
            self._current = None

    @property
    def current(self) -> Optional[Dict[str, Any]]:
        return dict(self._current) if self._current else None
