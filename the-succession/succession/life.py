"""The Succession -- the Ruling Oracle (Pillar II, GA-13 / GA-14).

The ONLY lawful source of life-status.  Registered courts issue sealed,
immutable rulings.  Two structural facts are enforced here:

1. There is no constructor from signals: no method of this class accepts
   a LivenessSignal or a LivenessSnapshot.  Theorem 1 is a type-level
   fact, not a policy hope.
2. Conflicting or reversing rulings require a panel of at least three
   judges (GA-14, Simultaneous Demise).  A single-judge court may issue
   a first ruling; only a panel may disagree with history.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional

from .errors import GrayAreaViolation, PanelError
from .keys import Principal, check_signature, sign_object


class LifeStatus(Enum):
    ALIVE = "alive"
    INCAPACITATED = "incapacitated"
    DECEASED = "deceased"
    RETIRED = "retired"  # voluntary retirement, warrant-backed (FR-4)


class SuccessionOutcome(Enum):
    """The two ways a court may resolve a dispute over a succession."""
    PROCEED = "proceed"
    REVERT = "revert"


LAWFUL_TRANSFER_STATUSES = (LifeStatus.INCAPACITATED, LifeStatus.DECEASED,
                            LifeStatus.RETIRED)
ADVERSE_STATUSES = (LifeStatus.INCAPACITATED, LifeStatus.DECEASED)
PANEL_THRESHOLD = 3


@dataclass(frozen=True)
class Ruling:
    """An immutable, court-sealed life-status ruling."""

    court_id: str
    jurisdiction: str
    principal_id: str
    status: LifeStatus
    case_id: str
    tick: int
    seal: bytes

    def payload(self) -> Dict:
        return {
            "court": self.court_id,
            "jurisdiction": self.jurisdiction,
            "principal": self.principal_id,
            "status": self.status.value,
            "case": self.case_id,
            "tick": self.tick,
        }

    def verify_seal(self, public: bytes) -> bool:
        return check_signature(public, self.payload(), self.seal)


class Court:
    """A registered court.  `panel_size` < 3 courts may issue first
    rulings; conflicts and reversals require a panel (GA-14)."""

    def __init__(self, court_id: str, jurisdiction: str,
                 principal: Principal, panel_size: int = 1) -> None:
        if panel_size < 1:
            raise ValueError("panel_size must be >= 1")
        self.court_id = court_id
        self.jurisdiction = jurisdiction
        self.principal = principal
        self.panel_size = panel_size


class RulingOracle:
    """Registry of courts and the ruling history they anchor."""

    def __init__(self, log=None) -> None:
        self._courts: Dict[str, Court] = {}
        self._history: Dict[str, List[Ruling]] = {}
        self._log = log

    # -- court registration (M-10: registered-court anchoring) ---------
    def register_court(self, court: Court) -> None:
        self._courts[court.court_id] = court

    def is_registered(self, court_id: str) -> bool:
        return court_id in self._courts

    # -- issuance --------------------------------------------------------
    def issue_life_ruling(self, court: Court, principal_id: str,
                          status: LifeStatus, case_id: str,
                          tick: int) -> Ruling:
        registered = self._courts.get(court.court_id)
        if registered is not court:
            raise GrayAreaViolation(
                f"court '{court.court_id}' is not registered with this "
                f"oracle; rulings must anchor in a registered court "
                f"(GA-11)", ga_id="GA-11")
        prior = self.life_status(principal_id)
        if prior is not None and prior != status:
            # A conflict with, or a reversal of, history: panel required.
            if court.panel_size < PANEL_THRESHOLD:
                raise PanelError(
                    f"conflicting or reversing life rulings require a "
                    f"panel of >= {PANEL_THRESHOLD} judges; "
                    f"'{court.court_id}' sits {court.panel_size} "
                    f"(GA-14)", ga_id="GA-14")
        ruling = Ruling(
            court_id=court.court_id, jurisdiction=court.jurisdiction,
            principal_id=principal_id, status=status, case_id=case_id,
            tick=tick,
            seal=sign_object(court.principal.secret, {
                "court": court.court_id,
                "jurisdiction": court.jurisdiction,
                "principal": principal_id,
                "status": status.value,
                "case": case_id,
                "tick": tick,
            }))
        self._history.setdefault(principal_id, []).append(ruling)
        if self._log is not None:
            self._log.append("life-ruling", {
                "court": court.court_id, "principal": principal_id,
                "status": status.value, "case": case_id,
                "panel": court.panel_size}, tick)
        return ruling

    # -- queries -----------------------------------------------------------
    def life_status(self, principal_id: str) -> Optional[LifeStatus]:
        rulings = self._history.get(principal_id)
        return rulings[-1].status if rulings else None

    def has_adverse_ruling(self, principal_id: str) -> bool:
        return self.life_status(principal_id) in ADVERSE_STATUSES

    def ruling_count(self, principal_id: str) -> int:
        return len(self._history.get(principal_id, []))
