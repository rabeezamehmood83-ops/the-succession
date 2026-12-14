"""The Succession — canonical data model.

Two-channel doctrine (INV5): every event belongs to exactly one channel.
    CRYPTO — proofs of possession, heartbeats, shard presentations (liveness)
    LEGAL  — filings, rulings, freezes, consent, nullity (life)
Neither channel may write the other's state. The Liveness/Life Gap theorem
("liveness is cryptographic, life is legal") is enforced here structurally.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


class Channel(Enum):
    CRYPTO = "crypto"
    LEGAL = "legal"


class VaultState(Enum):
    ACTIVE = "ACTIVE"                       # principal proving liveness
    SUSPECT = "SUSPECT"                     # top-tier silence; filings may open
    CONTESTED = "CONTESTED"                 # case open in the chartered court
    RULING_ESTABLISHED = "RULING_ESTABLISHED"  # final ruling; challenge window
    TRANSFERRING = "TRANSFERRING"           # reconstruction ceremony in flight
    SUCCEEDED = "SUCCEEDED"                 # trust root transferred to heir
    FROZEN = "FROZEN"                       # emergency freeze (time-boxed, F04)
    ROLLBACK_PENDING = "ROLLBACK_PENDING"   # nullity granted; re-adjudication


class RulingOutcome(Enum):
    ALIVE = "ALIVE"
    DECEASED = "DECEASED"
    INCAPACITATED = "INCAPACITATED"
    DISMISSED = "DISMISSED"
    NULLITY = "NULLITY"


class RulingLevel(Enum):
    TRIAL = 1
    APPEAL = 2
    FINAL = 3


class ProtocolViolation(Exception):
    """Raised (and recorded) whenever an actor attempts an illegal action."""

    def __init__(self, reason: str, detail: str = ""):
        self.reason = reason
        self.detail = detail
        super().__init__(f"{reason}: {detail}" if detail else reason)


@dataclass
class Actor:
    id: str
    role: str            # principal | heir | guardian | judge | officer | stranger
    jurisdiction: str = "XX"
    kind: str = "human"  # human | ai-agent | institution
    birth_day: int = 0   # used for heir competence (G10)


@dataclass
class HeartbeatSchedule:
    """(interval_days, grace_days) per tier, ascending severity (F10)."""
    tiers: List[Tuple[int, int]]

    @staticmethod
    def default() -> "HeartbeatSchedule":
        return HeartbeatSchedule(tiers=[(1, 1), (7, 7), (30, 30), (90, 90)])


@dataclass
class Charter:
    """The constitutional document of one vault. Mitigated at creation (F01)."""
    id: str
    jurisdiction: str                    # forum binding — no shopping (F01)
    k: int
    n: int
    schedule: HeartbeatSchedule = field(default_factory=HeartbeatSchedule.default)
    challenge_window_days: int = 30      # F03
    appeal_max: int = 2
    emergency_freeze_ttl_days: int = 14  # F04
    generation: int = 1
    heirs: List[str] = field(default_factory=list)
    heir_majority_rule: str = "unanimous"   # "unanimous" | "majority"
    ai_successor_allowed: bool = True       # G11 switch
    heir_competence_age: int = 0            # G10 switch (days)
    destroy_shards_on_succession: bool = True   # F08 strictness / G15 tradeoff
    escrow_shard: bool = False              # F07 social recovery (G07)
    succession_heirs_enabled: bool = True   # G08 secondary heir


@dataclass
class Ruling:
    case_id: str
    outcome: RulingOutcome
    level: RulingLevel
    jurisdiction: str
    judges: List[str]
    day: int
    prev_hash: str
    generation: int
    nullity_of: Optional[str] = None    # hash of the ruling being nullified
    ratification_of: Optional[str] = None  # foreign ruling admitted via comity
    hash: str = ""

    def canonical_bytes(self) -> bytes:
        payload = "|".join([
            self.case_id, self.outcome.value, str(self.level.value),
            self.jurisdiction, ",".join(self.judges), str(self.day),
            self.prev_hash, str(self.generation),
            self.nullity_of or "-", self.ratification_of or "-",
        ])
        return payload.encode("utf-8")


@dataclass
class Case:
    id: str
    filer: str
    kind: str                    # contest | inquiry | comity_request | nullity
    day: int
    jurisdiction: str            # locked to charter forum (F01)
    status: str = "open"         # open | closed
    bond: int = 100              # F12 economics
    evidence: List[Tuple[str, str]] = field(default_factory=list)  # (name, sha256)
    rulings: List[Ruling] = field(default_factory=list)
    appeal_count: int = 0
    final_ruling: Optional[Ruling] = None


@dataclass
class Event:
    """A protocol input. `channel` is policed at dispatch (INV5)."""
    channel: Channel
    actor_id: str
    kind: str
    day: int
    payload: Dict = field(default_factory=dict)


CRYPTO_KINDS = {"heartbeat", "hibernation_proof", "shard_present"}
LEGAL_KINDS = {
    "filing", "ruling", "appeal", "challenge", "consent",
    "freeze", "emergency_confirm", "nullity_request", "evidence",
}
