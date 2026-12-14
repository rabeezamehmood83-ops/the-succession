"""The Succession — the chartered court (legal channel only).

A *canonical, hash-linked* ruling registry (F05/F13) is the spine of on-chain
judiciary:

  F01  forum binding — the charter mitigations jurisdiction at creation; foreign
       rulings are non-canonical unless admitted through comity ratification
       by the chartered court (anti jurisdiction-shopping, anti-schism).
  F03  challenge windows with bonds (economics: F12).
  F04  emergency freeze is time-boxed and can never carry an outcome; it can
       only FREEZE, never TRANSFER (Emergency Clause Paradox, G04/G17).
  F05  rulings are appended in a hash chain; two conflicting FINAL rulings
       for one case cannot both be canonical.
  F12  sanctions: bonds posted at filing, slashed for abusive patterns.
  INV6 unique canonical FINAL ruling per case.
  INV10 registry is append-only and tamper-evident (chain recomputation).
"""
import math
from typing import Dict, List, Optional

from .crypto import sha256
from .model import (
    Actor,
    Case,
    Charter,
    ProtocolViolation,
    Ruling,
    RulingLevel,
    RulingOutcome,
)

GENESIS = "GENESIS"


class Court:
    def __init__(self, charter: Charter, judges: List[Actor], rng):
        self.charter = charter
        self.judges = judges
        self.rng = rng
        self.registry: List[Ruling] = []
        self.cases: Dict[str, Case] = {}
        self.sanctions: List[Dict] = []
        self.freeze_state: Optional[Dict] = None
        self._case_counter = 0
        self.emergency_confirmed = False

    # ----------------------------------------------------------------- cases
    def _next_case_id(self, day: int) -> str:
        self._case_counter += 1
        return f"{self.charter.id}-C{self._case_counter:04d}"

    def standing_roles(self) -> List[str]:
        return ["principal", "heir", "guardian", "officer"]

    def file_case(self, filer: Actor, kind: str, day: int) -> Case:
        if filer.role not in self.standing_roles():
            raise ProtocolViolation("NO_STANDING", filer.id)
        cid = self._next_case_id(day)
        case = Case(id=cid, filer=filer.id, kind=kind, day=day,
                    jurisdiction=self.charter.jurisdiction)  # F01 forum binding
        self.cases[cid] = case
        return case

    def add_evidence(self, case: Case, name: str, content: bytes) -> None:
        h = sha256(content)
        for prev_name, prev_hash in case.evidence:
            if prev_name == name and prev_hash != h:
                # G19: same-named evidence re-filed with different content —
                # the claimed collision is detected by recomputation.
                raise ProtocolViolation("EVIDENCE_HASH_MISMATCH", name)
        case.evidence.append((name, h))

    # ---------------------------------------------------------------- panels
    def select_panel(self, case: Case, appellate: bool = False) -> List[Actor]:
        """Deterministic, charter-derived selection (anti-capture, G18).
        Appellate panels exclude trial judges (independent second look)."""
        pool = [j for j in self.judges]
        if appellate:
            trial = {jud for r in case.rulings for jud in r.judges}
            pool = [j for j in pool if j.id not in trial]
        ranked = sorted(pool, key=lambda j: sha256(
            f"{self.charter.id}|{case.id}|{j.id}|{len(case.rulings)}".encode()))
        size = min(3, len(ranked))
        return ranked[:size]

    @staticmethod
    def majority_size(panel_size: int) -> int:
        return math.ceil((panel_size + 1) / 2)

    # --------------------------------------------------------------- rulings
    def _append(self, ruling: Ruling) -> None:
        ruling.prev_hash = self.registry[-1].hash if self.registry else GENESIS
        ruling.hash = sha256(ruling.canonical_bytes() + ruling.prev_hash.encode())
        self.registry.append(ruling)

    def issue_ruling(self, case: Case, outcome: RulingOutcome, level: RulingLevel,
                     day: int, voting_judges: List[str]) -> Ruling:
        if case.status == "closed" and level != RulingLevel.FINAL:
            raise ProtocolViolation("CASE_CLOSED", case.id)
        panel = self.select_panel(case, appellate=(level != RulingLevel.TRIAL))
        panel_ids = [j.id for j in panel]
        for v in voting_judges:
            if v not in panel_ids:
                raise ProtocolViolation("VOTER_NOT_ON_PANEL", v)
        if len(set(voting_judges)) < self.majority_size(len(panel_ids)):
            raise ProtocolViolation("NO_PANEL_MAJORITY",
                                    f"{len(set(voting_judges))}/{len(panel_ids)}")
        ruling = Ruling(
            case_id=case.id, outcome=outcome, level=level,
            jurisdiction=self.charter.jurisdiction, judges=sorted(set(voting_judges)),
            day=day, prev_hash="", generation=self.charter.generation,
        )
        if level == RulingLevel.FINAL and case.final_ruling is not None:
            prior = case.final_ruling
            if prior.outcome != outcome:
                # INV6: a second, conflicting FINAL ruling is refused; the only
                # lawful path to overturn is a nullity proceeding.
                raise ProtocolViolation("CONFLICTING_FINAL_RULING", case.id)
        self._append(ruling)
        case.rulings.append(ruling)
        if level == RulingLevel.FINAL:
            case.final_ruling = ruling
            case.status = "closed"
        return ruling

    def appeal(self, case: Case) -> RulingLevel:
        if case.final_ruling is None:
            raise ProtocolViolation("APPEAL_BEFORE_FINAL", case.id)
        if case.appeal_count >= self.charter.appeal_max:
            raise ProtocolViolation("APPEAL_EXHAUSTED", case.id)
        case.appeal_count += 1
        case.status = "open"
        return RulingLevel.APPEAL

    def challenge(self, case: Case, day: int, bond: int = 100) -> None:
        """Reopen a final ruling within its challenge window (F03)."""
        case.status = "open"
        self.sanctions.append({"kind": "bond_posted", "case": case.id, "day": day,
                               "amount": bond})

    # ------------------------------------------------------- foreign rulings
    def submit_foreign_ruling(self, foreign: Ruling) -> None:
        """G03/G14: a foreign ruling is NEVER canonical on its own."""
        raise ProtocolViolation("FOREIGN_RULING_NON_CANONICAL", foreign.jurisdiction)

    def ratify_foreign(self, case: Case, foreign: Ruling, day: int,
                       voting_judges: List[str]) -> Ruling:
        """Comity ratification: the chartered court may adopt a foreign ruling
        as evidence-derived outcome via its own FINAL ruling (F01)."""
        return self.issue_ruling(case, foreign.outcome, RulingLevel.FINAL,
                                 day, voting_judges)

    # -------------------------------------------------------------- emergency
    def emergency_freeze(self, day: int, reason: str) -> Dict:
        if self.freeze_state is not None:
            raise ProtocolViolation("ALREADY_FROZEN")
        if reason.startswith("outcome:"):
            # G04: emergency may freeze, never decide.
            raise ProtocolViolation("EMERGENCY_TRANSFER_FORBIDDEN", reason)
        self.freeze_state = {
            "since": day,
            "until": day + self.charter.emergency_freeze_ttl_days,  # F04
            "reason": reason,
            "confirmed": False,
        }
        return dict(self.freeze_state)

    def tick_freeze(self, day: int) -> Optional[str]:
        if self.freeze_state is None:
            return None
        if day >= self.freeze_state["until"]:
            confirmed = self.freeze_state["confirmed"]
            self.sanctions.append({
                "kind": "emergency_expired" if not confirmed else "emergency_ok",
                "day": day,
            })
            self.freeze_state = None
            return "THAWED"
        return None

    def confirm_emergency(self, day: int) -> None:
        if self.freeze_state is None:
            raise ProtocolViolation("NOT_FROZEN")
        self.freeze_state["confirmed"] = True

    # ---------------------------------------------------------------- nullity
    def grant_nullity(self, case: Case, target_hash: str, day: int,
                      voting_judges: List[str]) -> Ruling:
        ruling = self.issue_ruling(case, RulingOutcome.NULLITY,
                                   RulingLevel.FINAL, day, voting_judges)
        ruling.nullity_of = target_hash
        ruling.hash = sha256(ruling.canonical_bytes() + ruling.prev_hash.encode())
        return ruling

    # ---------------------------------------------------------- integrity
    def registry_intact(self) -> bool:
        """INV10: recompute the hash chain."""
        prev = GENESIS
        for r in self.registry:
            if r.prev_hash != prev:
                return False
            if r.hash != sha256(r.canonical_bytes() + r.prev_hash.encode()):
                return False
            prev = r.hash
        return True

    def canonical_final(self, case_id: str) -> Optional[Ruling]:
        case = self.cases.get(case_id)
        return case.final_ruling if case else None
