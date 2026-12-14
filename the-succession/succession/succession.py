"""The Succession -- the protocol core.

This module carries two coherent layers:

LAYER 1 — the SuccessionEngine (core reference engine):
    State machine SEALED -> ARMED -> (DISPUTED) -> CEREMONY -> EFFECTED,
    with DECLINED and REVERTED terminals.  Every guard failure carries the
    gray-area ID it defends (FR-12).  Theorem 1 (Liveness/Life Gap) is
    enforced as code: no code path may synthesize life-status from
    liveness signals (GA-13); the RulingOracle is the only lawful source.

LAYER 2 — SuccessionProtocol ( core-package reference):
    the two-channel ceremony gate used by tests/scenarios and
    tests/test_protocol.py (INV1..INV10 invariants).

Layer 1 API surface (consumers: succession/attacks.py,
tools/realdata_harness.py, succession/demo.py, tests/test_succession.py):
    State, SuccessionEngine, Warrant, StatuteRegistry,
    PersonhoodRegistry, RelianceLedger
"""
from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .errors import (AnchorError, AsymmetryError, CaptureError,
                     CeremonyError, ConsentError, DeadHandError,
                     EmergencyError, EvidenceError, JurisdictionError,
                     LifeGapError, PanelError, PersonhoodError,
                     RefusalError, RegisterPinError, RegressError,
                     RelianceError, SchismError, SelectionError,
                     StateError, WarrantError)
from .judicial import AdversarialCourt, EmergencyVeto
from .keys import HUMAN, Principal, canonical
from .life import LAWFUL_TRANSFER_STATUSES, LifeStatus, RulingOracle
from .liveness import LivenessSignal, LivenessSnapshot
from .log import SuccessionLog
from .primitives import shamir
from .quorum import Quorum
from .registry import GrayAreaRegister

# ===========================================================================
# LAYER 1 — the SuccessionEngine
# ===========================================================================


class State(Enum):
    """The protocol's lawful states.  Terminal: DECLINED, EFFECTED,
    REVERTED (each reachable only through its own gate)."""

    SEALED = "sealed"
    ARMED = "armed"
    DISPUTED = "disputed"
    CEREMONY = "ceremony"
    DECLINED = "declined"
    EFFECTED = "effected"
    REVERTED = "reverted"


@dataclass
class Warrant:
    """A bounded, human, epoch-scoped statutory warrant (GA-03/GA-12)."""

    officer: Principal
    jurisdiction: str
    epoch: int
    scope: Tuple[str, ...]
    valid_until: Optional[int]  # None = dead hand, refused (GA-12)


@dataclass
class Statute:
    jurisdiction: str
    requires_human_warrant: bool
    officer: Optional[Principal]


class StatuteRegistry:
    """What each jurisdiction's law demands of an effect (GA-03)."""

    def __init__(self) -> None:
        self._statutes: Dict[str, Statute] = {}

    def register(self, jurisdiction: str, requires_human_warrant: bool = True,
                 officer: Optional[Principal] = None) -> None:
        self._statutes[jurisdiction] = Statute(
            jurisdiction=jurisdiction,
            requires_human_warrant=requires_human_warrant,
            officer=officer)

    def for_jurisdiction(self, jurisdiction: str) -> Optional[Statute]:
        return self._statutes.get(jurisdiction)

    def requires_human_warrant(self, jurisdiction: str) -> bool:
        statute = self._statutes.get(jurisdiction)
        return bool(statute and statute.requires_human_warrant)


class PersonhoodRegistry:
    """Which jurisdictions recognize the successor as a person before the
    law (GA-16).  The protocol can verify keys; only law can recognize
    persons.  Recognition is an input, never a derivation."""

    def __init__(self, jurisdictions: Iterable[str] = ()) -> None:
        self._jurisdictions = set(jurisdictions)

    def recognizes(self, principal: Principal) -> bool:
        return principal.jurisdiction in self._jurisdictions

    def __len__(self) -> int:
        return len(self._jurisdictions)


class RelianceLedger:
    """Registered third-party reliance created by an effect (GA-22).
    Bare rollback over standing reliance is refused; reversal proceeds
    only against a compensation ruling (whose pricing has no protocol
    answer -- the register says so honestly)."""

    def __init__(self) -> None:
        self._entries: List[Dict[str, Any]] = []

    def register(self, party: str, amount: int) -> Dict[str, Any]:
        entry = {"party": party, "amount": amount}
        self._entries.append(entry)
        return entry

    @property
    def entries(self) -> List[Dict[str, Any]]:
        return list(self._entries)

    def __len__(self) -> int:
        return len(self._entries)


_DUTIES = (
    "uphold the chartered legal baseline",
    "preserve third-party reliance records",
    "submit to the chartered court's life rulings",
    "accept challenge-window review",
)


class SuccessionEngine:
    """The two-channel succession machine.

    Crypto channel: quorum arming, share custody, key reconstruction.
    Legal channel: challenges, life rulings, warrants, personhood,
    reliance.  The ceremony is the only door between them; `effect` is
    the only way to reach EFFECTED; nothing in this class accepts a
    liveness signal as a source of life-status (Theorem 1, GA-13).
    """

    def __init__(self, principal: Principal, successor: Principal,
                 quorum: Quorum, court: AdversarialCourt,
                 oracle: RulingOracle, register: GrayAreaRegister,
                 log: SuccessionLog, statutes: StatuteRegistry,
                 personhood: Optional[PersonhoodRegistry] = None,
                 reliance: Optional[RelianceLedger] = None,
                 veto: Optional[EmergencyVeto] = None,
                 legal_baseline: str = "unspecified",
                 window_ticks: int = 3, reattest_interval: int = 10) -> None:
        # GA-18 lives HERE, in the engine constructor: the successor must
        # never be able to select its own quorum.
        if quorum.selector_id == successor.principal_id:
            raise CaptureError(
                "the successor selected its own quorum; selection must be "
                "independent of the beneficiary (GA-18)", ga_id="GA-18")
        self.principal = principal
        self.successor = successor
        self.quorum = quorum
        self.court = court
        self.oracle = oracle
        self.register = register
        self.log = log
        self.statutes = statutes
        self.personhood = personhood or PersonhoodRegistry(
            (principal.jurisdiction,))
        self.reliance = reliance if reliance is not None else RelianceLedger()
        self.veto = veto if veto is not None else EmergencyVeto(log=log)
        self.legal_baseline = legal_baseline
        self.window_ticks = window_ticks
        self.reattest_interval = reattest_interval

        self.now = 0
        self._epoch = 0
        self.state = State.SEALED
        self._armed_at: Optional[int] = None
        self._principal_reattested_at: Optional[int] = None
        self._declined = False

        # Register pin (GA-20): the register is part of protocol state.
        self._pinned_register_digest = register.digest_of()

        # Epoch key custody: the root is split Shamir-style across the
        # seated guardians.  The engine keeps only a commitment.
        threshold = quorum.policy.threshold
        n = len(quorum.members)
        self._epoch_key = secrets.randbelow(shamir.FIELD)
        self.shares: List[Tuple[int, int]] = shamir.split_secret(
            self._epoch_key, threshold, n)
        self._key_bytes_len = (shamir.FIELD.bit_length() + 7) // 8
        self._key_commitment = hashlib.sha256(
            self._epoch_key.to_bytes(self._key_bytes_len, "big")).hexdigest()
        self.log.append("engine-created",
                        {"quorum_root": quorum.quorum_root(),
                         "register_digest": self._pinned_register_digest,
                         "key_commitment": self._key_commitment,
                         "threshold": threshold, "shares": n}, 0)

    # ------------------------------------------------------------------
    # clock
    # ------------------------------------------------------------------
    @property
    def epoch(self) -> int:
        return self._epoch

    def tick(self, n: int = 1) -> None:
        """Advance the logical clock; process veto sunsets (GA-09) and
        lapse stale capacity evidence (GA-15: one-way monitoring)."""
        for _ in range(max(0, n)):
            self.now += 1
            if self.veto.expired_unreviewed(self.now):
                actor = (self.veto.current or {}).get("actor", "unknown")
                self.veto.void(self.now)
                self.log.append("seizure-auto-reverted",
                                {"actor": actor,
                                 "note": "unreviewed emergency sunset"},
                                self.now)
            if (self._principal_reattested_at is not None
                    and self.now - self._principal_reattested_at
                    > self.reattest_interval):
                self._principal_reattested_at = None
                self.log.append("capacity-lapsed",
                                {"principal": self.principal.principal_id,
                                 "interval": self.reattest_interval},
                                self.now)

    # ------------------------------------------------------------------
    # crypto channel: arming and the ceremony
    # ------------------------------------------------------------------
    def arm(self, guardians: List[Principal]) -> str:
        """Threshold-arm the protocol for this epoch (GA-06/GA-07/GA-08)."""
        if self.state not in (State.SEALED, State.ARMED):
            raise StateError(
                f"arm from state {self.state.value} is not lawful; "
                f"the protocol re-arms only from SEALED")
        notice = {"act": "ARM", "epoch": self._epoch,
                  "principal": self.principal.principal_id,
                  "successor": self.successor.principal_id}
        signatures = {p.principal_id: p.sign(notice) for p in guardians}
        self.quorum.require_threshold(notice, signatures)
        self._armed_at = self.now
        # Arming is itself a capacity witness: the guardians countersign a
        # principal they have just dealt with (GA-15 evidence clock starts).
        self._principal_reattested_at = self.now
        self.state = State.ARMED
        self.log.append("armed",
                        {"epoch": self._epoch,
                         "quorum_root": self.quorum.quorum_root()},
                        self.now)
        return self.quorum.quorum_root()

    def attest_principal_capacity(self) -> None:
        """One-way capacity monitoring (GA-15): while armed, the principal
        must keep re-attesting capacity or the ceremony stays shut."""
        self._principal_reattested_at = self.now
        self.log.append("capacity-reattested",
                        {"principal": self.principal.principal_id},
                        self.now)

    def ceremony(self, shares: List[Tuple[int, int]],
                 guardians: List[Principal]) -> int:
        """Reconstruct the epoch key from threshold shares presented by
        seated guardians (crypto channel only -- it confers NO authority)."""
        if self._declined or self.state is State.DECLINED:
            raise RefusalError(
                "the successor declined the succession; the refusal holds "
                "(GA-05)", ga_id="GA-05")
        if self.state is not State.ARMED:
            raise StateError(
                f"ceremony requires the ARMED state; engine is "
                f"{self.state.value}")
        if self.veto.active(self.now):
            raise EmergencyError(
                "an emergency veto stands; the ceremony is suspended "
                "(GA-10)", ga_id="GA-10")
        if (self._armed_at is None
                or self.now - self._armed_at < self.window_ticks):
            raise StateError(
                f"the challenge window is still open "
                f"({self.window_ticks - (self.now - (self._armed_at or 0))} "
                f"tick(s) remaining)")
        if self._principal_reattested_at is None:
            raise AsymmetryError(
                "principal capacity evidence has lapsed and was never "
                "re-attested; silence may not be read as consent to be "
                "succeeded (GA-15)", ga_id="GA-15")
        seated = {g.guardian_id: g for g in self.quorum.members}
        for p in guardians:
            member = seated.get(p.principal_id)
            if member is None or member.principal.public != p.public:
                raise SelectionError(
                    f"ceremony signer '{p.principal_id}' does not match a "
                    f"seated guardian (GA-07)", ga_id="GA-07")
        threshold = self.quorum.policy.threshold
        if len(guardians) < threshold:
            raise CeremonyError(
                f"ceremony presented {len(guardians)} signers; threshold "
                f"is {threshold}")
        by_index = {x: y for x, y in self.shares}
        clean: List[Tuple[int, int]] = []
        for share in shares:
            if (not isinstance(share, tuple) or len(share) != 2
                    or share[0] not in by_index
                    or by_index[share[0]] != share[1]):
                raise CeremonyError(
                    "presented share does not match the epoch split "
                    "record")
        seen = set()
        for share in shares:
            if share[0] in seen:
                continue
            seen.add(share[0])
            clean.append(share)
        if len(clean) < threshold:
            raise CeremonyError(
                f"only {len(clean)} distinct valid shares; threshold is "
                f"{threshold}")
        key = shamir.combine_shares(clean[:threshold])
        key_bytes = key.to_bytes(self._key_bytes_len, "big")
        if hashlib.sha256(key_bytes).hexdigest() != self._key_commitment:
            raise CeremonyError(
                "reconstructed key fails the epoch commitment")
        self.state = State.CEREMONY
        self.log.append("ceremony-completed",
                        {"threshold": threshold,
                         "shards": len(self.shares)}, self.now)
        return key_bytes

    # ------------------------------------------------------------------
    # legal channel: challenges, vetoes, decline, drift, reliance
    # ------------------------------------------------------------------
    def challenge(self, party_id: str, reason: str, bond: int,
                  evidence_sources: Iterable[str]) -> Dict[str, Any]:
        if self.state is not State.ARMED:
            raise StateError(
                f"challenge requires the ARMED state; engine is "
                f"{self.state.value}")
        case = self.court.file_challenge(party_id, reason, bond,
                                         evidence_sources, self.now)
        self.state = State.DISPUTED
        return case

    def challenge_via(self, court: AdversarialCourt, party_id: str,
                      reason: str, bond: int,
                      evidence_sources: Iterable[str]) -> Dict[str, Any]:
        """Venue is pinned for the life of the protocol (GA-02)."""
        if court.venue != self.court.venue:
            raise JurisdictionError(
                f"venue '{court.venue}' is not the pinned venue "
                f"'{self.court.venue}' (GA-02)", ga_id="GA-02")
        return self.challenge(party_id, reason, bond, evidence_sources)

    def resolve_challenge(self, court, case: Dict[str, Any],
                          outcome, reasoning_digest: str,
                          judges: List[str]) -> str:
        """A panel resolves the dispute (GA-14: never a single judge)."""
        if self.state is not State.DISPUTED:
            raise StateError(
                f"resolve_challenge requires the DISPUTED state; engine "
                f"is {self.state.value}")
        if not self.oracle.is_registered(court.court_id):
            from .errors import JurisdictionError as _J
            raise _J(
                f"court '{court.court_id}' is not registered with the "
                f"oracle (GA-02)", ga_id="GA-02")
        if len(judges) < 3:
            raise PanelError(
                f"resolving a dispute requires a panel of >= 3 judges; "
                f"{len(judges)} sat (GA-14)", ga_id="GA-14")
        self.log.append("challenge-resolved",
                        {"case": case.get("id"),
                         "outcome": outcome.value,
                         "judges": sorted(judges),
                         "reasoning": reasoning_digest}, self.now)
        if outcome.value == "proceed":
            # Re-armed, but the challenge-window clock is NOT reset: the
            # window already ran and the panel has spoken.
            self.state = State.ARMED
            verdict = "challenge dismissed; protocol re-armed"
        else:
            self.state = State.REVERTED
            verdict = "challenge upheld; succession reverted"
        return verdict

    def decline(self) -> None:
        """The successor's refusal is protocol-visible and holds (GA-05)."""
        if self.state not in (State.SEALED, State.ARMED):
            raise StateError(
                f"decline from state {self.state.value} is not lawful")
        self._declined = True
        self.state = State.DECLINED
        self.log.append("successor-declined",
                        {"successor": self.successor.principal_id},
                        self.now)

    def emergency_seize(self, actor: str, reason: str,
                        expires_at: Optional[int] = None) -> Dict[str, Any]:
        """Emergency may only freeze, never transfer (GA-09/GA-10)."""
        return self.veto.invoke(actor, reason, expires_at, self.now)

    def report_drift(self, new_baseline: str) -> str:
        """Doctrine drift (GA-17): the law moved under the protocol.
        No retroactive application -- the protocol re-arms under its
        chartered baseline."""
        if new_baseline == self.legal_baseline:
            return "no drift detected; baseline unchanged"
        if self.state in (State.ARMED, State.DISPUTED, State.CEREMONY,
                          State.EFFECTED):
            # Even an effected succession reopens under doctrinal drift:
            # the protocol forces re-arm, never retroactivity.
            self.state = State.SEALED
            self._armed_at = None
            self._principal_reattested_at = None
        self.log.append("doctrine-drift",
                        {"observed": new_baseline,
                         "chartered": self.legal_baseline}, self.now)
        return (f"legal baseline drift detected "
                f"({self.legal_baseline} -> {new_baseline}); no "
                f"retroactive application: re-arm required under the "
                f"chartered baseline")

    def re_anchor(self, pillars: List[str]) -> str:
        """Re-anchoring (GA-19): total institutional collapse has no
        in-protocol answer; at least one living pillar plus a verified
        log are required."""
        if not pillars:
            raise AnchorError(
                "re-anchoring with zero pillars refused; total collapse "
                "has no in-protocol answer (GA-19)", ga_id="GA-19")
        if not self.log.verify():
            raise AnchorError(
                "the succession log fails verification; re-anchoring "
                "refused (GA-19)", ga_id="GA-19")
        self._epoch += 1
        self.log.append("re-anchored",
                        {"pillars": sorted(pillars),
                         "epoch": self._epoch}, self.now)
        return (f"re-anchored to {len(pillars)} pillar(s); "
                f"epoch advanced to {self._epoch}")

    def register_reliance(self, party: str, amount: int) -> Dict[str, Any]:
        entry = self.reliance.register(party, amount)
        self.log.append("reliance-registered",
                        {"party": party, "amount": amount}, self.now)
        return entry

    def revert(self) -> str:
        """Rollback (GA-22): lawful only against a compensation ruling
        when third-party reliance stands; otherwise bare rollback is
        refused."""
        if self.state is not State.EFFECTED:
            raise StateError(
                f"revert requires the EFFECTED state; engine is "
                f"{self.state.value}")
        if len(self.reliance) > 0:
            raise RelianceError(
                f"{len(self.reliance)} reliance record(s) stand; bare "
                f"rollback refused -- reversal proceeds only against a "
                f"compensation ruling (GA-22)", ga_id="GA-22")
        self.state = State.REVERTED
        self.log.append("reverted", {"epoch": self._epoch}, self.now)
        return "succession reverted"

    def consume_verifier_chain(self, chain: Dict[str, Any]) -> None:
        """GA-11: the infinite regress of verifiers is acknowledged, not
        solved.  No self-validating chain may enter the protocol."""
        raise RegressError(
            f"no verifier chain may self-validate; anchoring requires "
            f"externally registered institutions (GA-11); refused "
            f"chain: {chain}")

    # ------------------------------------------------------------------
    # the gate: effect
    # ------------------------------------------------------------------
    def expected_duties_payload(self) -> Dict[str, Any]:
        """The canonical duties summary the successor must co-sign (GA-04,
        dual-key inauguration)."""
        return {"act": "COMPREHENSION", "epoch": self._epoch,
                "principal": self.principal.principal_id,
                "successor": self.successor.principal_id,
                "duties": list(_DUTIES)}

    def effect(self, evidence_sources: Iterable[str],
               comprehension_payload: Optional[Dict[str, Any]],
               comprehension_signature: Optional[bytes],
               human_warrant: Optional[Warrant],
               liveness_signals: Optional[Any] = None) -> str:
        """The ONLY path to EFFECTED: the legal+crypto conjunction."""
        # (1) Theorem 1 first: signals are never a source of life-status.
        if liveness_signals is not None:
            raise LifeGapError(
                "effect() refuses liveness signals: life-status is a "
                "court ruling, not a derivation (GA-13)")
        # (2) The successor's refusal holds above everything (GA-05).
        if self._declined or self.state is State.DECLINED:
            raise RefusalError(
                "the successor declined; effect is refused (GA-05)",
                ga_id="GA-05")
        # (3) Evidence: at least two independent sources (GA-21).
        sources = list(dict.fromkeys(evidence_sources))
        if len(sources) < 2:
            raise EvidenceError(
                f"effect carries {len(sources)} evidence source(s); "
                f"single-source input is rejected as poisonable "
                f"(GA-21)", ga_id="GA-21")
        # (4) Statutory warrant: human, registered, bounded, current
        #     (GA-03 / GA-12).  The law's preconditions are checked before
        #     the machine's state: a court will not even look at a
        #     proceeding that is missing its warrant.
        jurisdiction = self.principal.jurisdiction
        if self.statutes.requires_human_warrant(jurisdiction):
            if human_warrant is None:
                raise WarrantError(
                    "this jurisdiction requires a human statutory "
                    "warrant for effect; none presented (GA-03)",
                    ga_id="GA-03")
            warrant = human_warrant
            if warrant.officer.kind != HUMAN:
                raise WarrantError(
                    "the warrant officer is not a human statutory "
                    "officer (GA-03)", ga_id="GA-03")
            statute = self.statutes.for_jurisdiction(jurisdiction)
            if (statute is None or statute.officer is None
                    or warrant.officer.public != statute.officer.public):
                raise WarrantError(
                    "the warrant officer is not the registered statutory "
                    "officer for this jurisdiction (GA-03)",
                    ga_id="GA-03")
            if warrant.valid_until is None:
                raise DeadHandError(
                    "dead-hand warrant refused: authority must be "
                    "bounded (GA-12)", ga_id="GA-12")
            if warrant.valid_until <= self.now:
                raise DeadHandError(
                    "the warrant has expired (GA-12)", ga_id="GA-12")
            if warrant.epoch != self._epoch:
                raise DeadHandError(
                    "the warrant is scoped to another epoch (GA-12)",
                    ga_id="GA-12")
            if "effect" not in tuple(warrant.scope):
                raise DeadHandError(
                    "the warrant does not scope 'effect' (GA-12)",
                    ga_id="GA-12")
        # (5) Double effect is a schism (GA-08): one canon only.
        if self.state is State.EFFECTED:
            raise SchismError(
                "the succession has already been effected; a second "
                "effect would create a second canon (GA-08)",
                ga_id="GA-08")
        if self.state is not State.CEREMONY:
            raise StateError(
                f"effect requires the CEREMONY state; engine is "
                f"{self.state.value}")
        # (6) Emergency vetoes suspend, never decide (GA-10).
        if self.veto.active(self.now):
            raise EmergencyError(
                "an emergency veto stands; effect is suspended (GA-10)",
                ga_id="GA-10")
        # (7) The pinned register (GA-20).
        if self.register.digest_of() != self._pinned_register_digest:
            raise RegisterPinError(
                "the gray-area register changed after arming; effect "
                "refused (GA-20)", ga_id="GA-20")
        # (8) Personhood of the successor (GA-16).
        if not self.personhood.recognizes(self.successor):
            raise PersonhoodError(
                f"jurisdiction does not recognize successor "
                f"'{self.successor.principal_id}' as a person before the "
                f"law (GA-16)", ga_id="GA-16")
        # (9) Dual-key inauguration: the successor co-signs the duties
        #     summary (GA-04).
        if comprehension_payload is None or comprehension_signature is None:
            raise ConsentError(
                "the successor's comprehension attestation is missing "
                "(GA-04)", ga_id="GA-04")
        if canonical(comprehension_payload) \
                != canonical(self.expected_duties_payload()):
            raise ConsentError(
                "the comprehension payload does not match the canonical "
                "duties summary (GA-04)", ga_id="GA-04")
        if not self.successor.verify(comprehension_payload,
                                     comprehension_signature):
            raise ConsentError(
                "the comprehension signature does not verify under the "
                "successor's key (GA-04)", ga_id="GA-04")
        # (10) The legal conjunct: a lawful, court-issued life ruling
        #      (Theorem 1's other half).
        status = self.oracle.life_status(self.principal.principal_id)
        if status not in LAWFUL_TRANSFER_STATUSES:
            raise LifeGapError(
                "no lawful life ruling stands for the principal; "
                "liveness signals cannot substitute for one (GA-13)")
        self.state = State.EFFECTED
        self.log.append("effected",
                        {"successor": self.successor.principal_id,
                         "status": status.value,
                         "evidence": sources,
                         "epoch": self._epoch}, self.now)
        return (f"succession effected to '{self.successor.principal_id}' "
                f"under ruling {status.value}")


# ===========================================================================
# LAYER 2 — SuccessionProtocol ( core-package reference; see module doc)
# ===========================================================================

from .model import (Actor, Channel, Charter, CRYPTO_KINDS, Event,
                    LEGAL_KINDS, ProtocolViolation, Ruling, RulingLevel,
                    RulingOutcome, VaultState)
from .crypto import KeyRing, verify
from .custody import CustodyVault
from .heartbeat import LivenessEngine
from .judiciary import Court

TERMINAL_LEGAL_OUTCOMES = {RulingOutcome.DECEASED,
                           RulingOutcome.INCAPACITATED}
LIFE_STATES = {VaultState.ACTIVE, VaultState.SUSPECT, VaultState.CONTESTED,
               VaultState.RULING_ESTABLISHED, VaultState.TRANSFERRING,
               VaultState.FROZEN, VaultState.ROLLBACK_PENDING}


class SuccessionProtocol:
    """The  two-channel reference protocol (used by tests/scenarios
    and tests/test_protocol.py).  Supreme law: INV1, the Life-Gap."""

    def __init__(self, charter: Charter, principal: Actor, heirs: List[Actor],
                 guardians: List[Actor], judges: List[Actor], keys: KeyRing,
                 rng, now: int = 0, root_secret: Optional[int] = None,
                 extras: Optional[List[Actor]] = None):
        self.charter = charter
        self.keys = keys
        self.rng = rng
        self.now = now
        self.state = VaultState.ACTIVE
        self.liveness = LivenessEngine(charter, now)
        self.vault = CustodyVault(charter, rng)
        self.court = Court(charter, judges, rng)
        self._registry: Dict[str, Actor] = {a.id: a for a in
                                            [principal, *heirs, *guardians,
                                             *judges, *(extras or [])]}
        self.principal = principal
        self.heirs: Dict[str, Actor] = {h.id: h for h in heirs}
        self.guardians: Dict[str, Actor] = {g.id: g for g in guardians}
        self.final_ruling: Optional[Ruling] = None
        self.window_remaining = 0
        self.consent: Dict[str, int] = {}
        self.heir_keys: Dict[str, bytes] = {}
        self.frozen_prev: Optional[VaultState] = None
        self.nullity_hash: Optional[str] = None
        self.revocation_day: Optional[int] = None
        self.ceremony_log: List[Dict] = []
        self.event_log: List[Tuple[int, str, str]] = []
        self.violations: List[Tuple[str, str]] = []
        self._history: List[Tuple[int, str, str, str]] = []

        if root_secret is None:
            root_secret = self.rng.randrange(1, 2**256 - 2**32 - 978)
        self.vault.initialize(root_secret, list(self.guardians.keys()))
        self._root_seen: Optional[int] = None

    def _transition(self, to: VaultState, why: str) -> None:
        self._history.append((self.now, self.state.value, to.value, why))
        self.state = to

    def _reject(self, reason: str, detail: str = "") -> None:
        self.violations.append((reason, detail))

    def _guard(self, condition: bool, reason: str, detail: str = "") -> None:
        if not condition:
            self._reject(reason, detail)
            raise ProtocolViolation(reason, detail)

    def _verify_principal_sig(self, ev: Event) -> bool:
        msg = f"{self.charter.id}|{ev.kind}|{ev.day}".encode()
        sig = ev.payload.get("sig", b"")
        return verify(self.keys.pub.get(ev.actor_id, b""), msg, sig)

    def process(self, ev: Event) -> None:
        if ev.kind in CRYPTO_KINDS and ev.channel != Channel.CRYPTO:
            self._guard(False, "CHANNEL_VIOLATION", f"{ev.kind} tagged {ev.channel.value}")
        if ev.kind in LEGAL_KINDS and ev.channel != Channel.LEGAL:
            self._guard(False, "CHANNEL_VIOLATION", f"{ev.kind} tagged {ev.channel.value}")
        handler = {
            "heartbeat": self.on_heartbeat,
            "hibernation_proof": self.on_hibernation_proof,
            "filing": self.on_filing,
            "ruling": self.on_ruling,
            "appeal": self.on_appeal,
            "challenge": self.on_challenge,
            "consent": self.on_consent,
            "freeze": self.on_freeze,
            "emergency_confirm": self.on_emergency_confirm,
            "nullity_request": self.on_nullity_request,
            "evidence": self.on_evidence,
        }.get(ev.kind)
        if handler is None:
            self._guard(False, "UNKNOWN_EVENT_KIND", ev.kind)
        self.now = max(self.now, ev.day)
        handler(ev)

    # -------------------------------------------------------- crypto channel
    def on_heartbeat(self, ev: Event) -> None:
        self._guard(self._verify_principal_sig(ev), "BAD_SIGNATURE", ev.actor_id)
        if self.state == VaultState.SUCCEEDED:
            self._guard(False, "SUCCEEDED_IRREVERSIBLE_WITHOUT_NULLITY")
        if self.final_ruling is not None and \
                self.final_ruling.outcome in TERMINAL_LEGAL_OUTCOMES:
            self._guard(False, "FINAL_RULING_SUPREMACY",
                        "heartbeat cannot overturn a final legal ruling")
        if self.state == VaultState.CONTESTED:
            self._guard(False, "CONTESTED_LIVENESS_OVERRIDE_BLOCKED",
                        "while a case is open, only the court may speak on life")
        self.liveness.on_beat(ev.day)
        if self.state == VaultState.SUSPECT:
            self._transition(VaultState.ACTIVE, "heartbeat restored (F14)")

    def on_hibernation_proof(self, ev: Event) -> None:
        self._guard(self._verify_principal_sig(ev), "BAD_SIGNATURE", ev.actor_id)
        self._guard(ev.payload.get("attested") is True, "HIBERNATION_UNATTESTED")
        if self.state in (VaultState.CONTESTED, VaultState.RULING_ESTABLISHED,
                          VaultState.SUCCEEDED):
            self._guard(False, "LEGAL_CHANNEL_SUPREMACY",
                        "hibernation proof cannot override open legal process")
        self.liveness.on_beat(ev.day)
        if self.state == VaultState.SUSPECT:
            self._transition(VaultState.ACTIVE, "hibernation proof accepted (F14)")

    # ---------------------------------------------------------- legal channel
    def on_filing(self, ev: Event) -> None:
        self._guard(self.state != VaultState.FROZEN, "VAULT_FROZEN_FILING_LOCKED",
                    "litigation pauses while the vault is frozen (F04)")
        filer = self._actor(ev.actor_id)
        kind = ev.payload.get("case_kind", "contest")
        if self.state == VaultState.SUCCEEDED and kind != "nullity":
            self._guard(False, "POST_SUCCESSION_FILING_FORBIDDEN", kind)
        case = self.court.file_case(filer, kind, ev.day)
        if kind == "contest" and self.state in LIFE_STATES - {
                VaultState.CONTESTED, VaultState.RULING_ESTABLISHED,
                VaultState.TRANSFERRING, VaultState.SUCCEEDED,
                VaultState.ROLLBACK_PENDING}:
            self._transition(VaultState.CONTESTED, f"case {case.id} filed by {filer.id}")
        ev.payload["case_id"] = case.id

    def _actor(self, actor_id: str) -> Actor:
        if actor_id in self._registry:
            return self._registry[actor_id]
        return Actor(id=actor_id, role="stranger")

    def on_evidence(self, ev: Event) -> None:
        case = self.court.cases.get(ev.payload.get("case_id"))
        self._guard(case is not None, "UNKNOWN_CASE")
        self.court.add_evidence(case, ev.payload.get("name", "doc"),
                                ev.payload.get("content", b""))

    def on_ruling(self, ev: Event) -> None:
        case = self.court.cases.get(ev.payload.get("case_id"))
        self._guard(case is not None, "UNKNOWN_CASE")
        outcome = RulingOutcome(ev.payload["outcome"])
        level = RulingLevel(ev.payload.get("level", 1))
        ruling = self.court.issue_ruling(case, outcome, level, ev.day,
                                         ev.payload.get("judges", []))
        self.event_log.append((ev.day, "ruling", f"{case.id}:{outcome.value}:{level.name}"))
        if outcome == RulingOutcome.DISMISSED and level == RulingLevel.FINAL:
            if self.state == VaultState.CONTESTED:
                self._transition(VaultState.ACTIVE, "final DISMISSED ruling")
        elif outcome == RulingOutcome.ALIVE and level == RulingLevel.FINAL:
            self.final_ruling = None
            self.window_remaining = 0
            if self.state in (VaultState.CONTESTED, VaultState.RULING_ESTABLISHED,
                              VaultState.SUSPECT):
                self._transition(VaultState.ACTIVE, "final ALIVE ruling")
        elif outcome in TERMINAL_LEGAL_OUTCOMES and level == RulingLevel.FINAL:
            self.final_ruling = ruling
            self.window_remaining = self.charter.challenge_window_days
            self._transition(VaultState.RULING_ESTABLISHED,
                             f"final {outcome.value} ruling; window opens")

    def on_appeal(self, ev: Event) -> None:
        case = self.court.cases.get(ev.payload.get("case_id"))
        self._guard(case is not None, "UNKNOWN_CASE")
        self.court.appeal(case)
        if self.state == VaultState.RULING_ESTABLISHED:
            self._transition(VaultState.CONTESTED, "appeal filed; window voided")

    def on_challenge(self, ev: Event) -> None:
        self._guard(self.state == VaultState.RULING_ESTABLISHED,
                    "CHALLENGE_OUTSIDE_WINDOW")
        self._guard(self.window_remaining > 0, "CHALLENGE_WINDOW_CLOSED")
        case = self.court.cases.get(ev.payload.get("case_id"))
        self._guard(case is not None, "UNKNOWN_CASE")
        self.court.challenge(case, ev.day, bond=ev.payload.get("bond", 100))
        self._transition(VaultState.CONTESTED, "bonded challenge (F03)")
        self.final_ruling = None
        self.window_remaining = 0

    def on_consent(self, ev: Event) -> None:
        heir = self.heirs.get(ev.actor_id)
        self._guard(heir is not None, "NOT_A_CHARTERED_HEIR", ev.actor_id)
        self._guard(ev.day - heir.birth_day >= self.charter.heir_competence_age,
                    "HEIR_INCOMPETENT", heir.id)
        if heir.kind == "ai-agent":
            self._guard(self.charter.ai_successor_allowed, "AI_SUCCESSOR_FORBIDDEN")
        msg = f"consent|{self.charter.id}|{ev.day}".encode()
        sig = ev.payload.get("sig", b"")
        pk = ev.payload.get("new_pubkey", self.keys.pub.get(heir.id, b""))
        self._guard(verify(pk, msg, sig), "BAD_HEIR_SIGNATURE", heir.id)
        self.consent[heir.id] = ev.day
        self.heir_keys[heir.id] = pk

    def on_freeze(self, ev: Event) -> None:
        actor = self._actor(ev.actor_id)
        self._guard(actor.role in ("officer", "judge"),
                    "NO_FREEZE_STANDING", ev.actor_id)
        self._guard(self.state not in (VaultState.SUCCEEDED,
                                       VaultState.ROLLBACK_PENDING),
                    "FREEZE_AFTER_SUCCESSION_FORBIDDEN")
        self._guard(self.state != VaultState.FROZEN, "ALREADY_FROZEN")
        self.frozen_prev = self.state
        self.court.emergency_freeze(ev.day, ev.payload.get("reason", "unspecified"))
        self._transition(VaultState.FROZEN, "emergency freeze (F04)")

    def on_emergency_confirm(self, ev: Event) -> None:
        self.court.confirm_emergency(ev.day)

    def on_nullity_request(self, ev: Event) -> None:
        case = self.court.cases.get(ev.payload.get("case_id"))
        self._guard(case is not None, "UNKNOWN_CASE")
        target = ev.payload.get("target_hash", "")
        if self.state == VaultState.SUCCEEDED:
            self._guard(target == (self.final_ruling.hash if self.final_ruling else ""),
                        "NULLITY_TARGET_MISMATCH")

    # --------------------------------------------------------------- clocks
    def tick(self, day: int) -> None:
        self.now = day
        thaw = self.court.tick_freeze(day)
        if thaw and self.state == VaultState.FROZEN:
            self._transition(self.frozen_prev or VaultState.ACTIVE,
                             "freeze TTL expired; auto-thaw (F04)")
            self.frozen_prev = None
        if self.state == VaultState.ACTIVE:
            if self.liveness.tick(day) == "SUSPECT":
                self._transition(VaultState.SUSPECT, "top-tier silence (F10)")
        elif self.state == VaultState.RULING_ESTABLISHED and self.window_remaining > 0:
            self.window_remaining -= 1

    # ------------------------------------------------------------- ceremony
    def attempt_transfer(self, case_id: str, presentations: Dict[str, Tuple[int, int]],
                         heir_id: str, acceptance_sig: bytes, day: int) -> None:
        self._guard(self.court.freeze_state is None, "FROZEN",
                    "ceremony blocked by emergency freeze")
        self._guard(self.state == VaultState.RULING_ESTABLISHED,
                    "TRANSFER_NOT_PERMITTED_IN_STATE", self.state.value)
        r = self.court.canonical_final(case_id)
        self._guard(r is not None, "NO_CANONICAL_FINAL_RULING")
        self._guard(r.outcome in TERMINAL_LEGAL_OUTCOMES,
                    "RULING_NOT_TERMINAL", r.outcome.value)
        self._guard(self.window_remaining <= 0, "CHALLENGE_WINDOW_OPEN",
                    f"{self.window_remaining}d left")
        self._guard(heir_id in self.consent, "HEIR_CONSENT_MISSING", heir_id)
        if self.charter.heir_majority_rule == "unanimous" and len(self.heirs) > 1:
            missing = [h.id for h in self.heirs.values() if h.id not in self.consent]
            self._guard(not missing, "HEIR_CONSENT_MISSING", ",".join(missing))
        heir = self.heirs.get(heir_id)
        if heir is not None and heir.kind == "ai-agent":
            self._guard(self.charter.ai_successor_allowed, "AI_SUCCESSOR_FORBIDDEN")
        pk = self.heir_keys.get(heir_id, b"")
        msg = f"accept|{self.charter.id}|{case_id}|{day}".encode()
        self._guard(pk and verify(pk, msg, acceptance_sig),
                    "STALE_OR_INVALID_HEIR_KEY", heir_id)
        root = self.vault.present_and_reconstruct(presentations)
        self._root_seen = root
        self._transition(VaultState.TRANSFERRING, "reconstruction ceremony")
        self.vault.revoke(r.hash, day)
        self.revocation_day = day
        self.ceremony_log.append({
            "day": day, "case_id": case_id, "heir": heir_id,
            "ruling_hash": r.hash, "fingerprint": self.vault.fingerprint,
        })
        self._transition(VaultState.SUCCEEDED, "trust root succeeded to heir")

    def attempt_rollback(self, nullity_ruling_hash: str, day: int) -> None:
        self._guard(self.state == VaultState.SUCCEEDED, "ROLLBACK_NOT_PERMITTED",
                    self.state.value)
        null = next((r for r in self.court.registry
                     if r.hash == nullity_ruling_hash and r.nullity_of), None)
        self._guard(null is not None, "NO_NULLITY_RULING")
        self.nullity_hash = nullity_ruling_hash
        self._transition(VaultState.ROLLBACK_PENDING, "nullity granted; re-adjudication")

    def resolve_rollback(self, restore: bool, day: int) -> None:
        self._guard(self.state == VaultState.ROLLBACK_PENDING, "NOT_ROLLBACK_PENDING")
        if restore:
            self.vault.unrevoke()
            self.final_ruling = None
            self.nullity_hash = None
            self.revocation_day = None
            self._transition(VaultState.ACTIVE, "nullity restored principal (G15)")
        else:
            self._transition(VaultState.SUCCEEDED, "nullity re-affirmed succession")

    # ------------------------------------------------------------ reshard
    def reshard(self, new_params: Dict, guardian_ids: List[str], day: int,
                principal_sig_ok: bool = True,
                presentations: Optional[Dict[str, Tuple[int, int]]] = None) -> None:
        self._guard(self.state == VaultState.ACTIVE, "RESHARD_STATE_GATE",
                    self.state.value)
        self._guard(principal_sig_ok, "RESHARD_UNSIGNED")
        self._guard(presentations is not None, "RESHARD_REQUIRES_QUORUM_CEREMONY")
        root = self.vault.present_and_reconstruct(presentations or {})
        fresh = Charter(**{**self.charter.__dict__,
                           "generation": self.charter.generation + 1,
                           **new_params})
        self.vault.reshard(root, fresh, guardian_ids)
        self.court.charter = fresh
        self.charter = fresh

    # ------------------------------------------------------------ invariants
    def snapshot_invariants(self) -> List[Tuple[str, bool, str]]:
        out: List[Tuple[str, bool, str]] = []
        if self.state == VaultState.SUCCEEDED:
            ok = (self.final_ruling is not None
                  and self.final_ruling.outcome in TERMINAL_LEGAL_OUTCOMES
                  and bool(self.consent)
                  and self.revocation_day is not None
                  and self.ceremony_log)
            out.append(("INV1_LIFE_GAP", ok,
                        "succeeded without full legal+crypto conjunction" if not ok else ""))
        if self.state == VaultState.SUCCEEDED:
            ok = self.vault.revocation_record is not None
            out.append(("INV2_NO_SILENT_ROLLBACK", ok, "missing revocation record"))
        if self.state == VaultState.ACTIVE and self.nullity_hash is None \
                and self.revocation_day is not None:
            out.append(("INV2_NO_SILENT_ROLLBACK", False,
                        "ACTIVE after revocation without nullity"))
        if self.state == VaultState.FROZEN:
            fs = self.court.freeze_state
            out.append(("INV3_FREEZE_BOUNDED", fs is not None and "until" in fs,
                        "unbounded freeze"))
        finals: Dict[str, Ruling] = {}
        inv6 = True
        for r in self.court.registry:
            if r.level == RulingLevel.FINAL and r.outcome != RulingOutcome.NULLITY:
                key = r.case_id
                if key in finals and finals[key].outcome != r.outcome:
                    inv6 = False
                finals[key] = r
        out.append(("INV6_CANONICAL_UNIQUENESS", inv6, "conflicting finals"))
        out.append(("INV10_REGISTRY_INTACT", self.court.registry_intact(),
                    "hash chain broken"))
        return out

    def all_invariants_hold(self) -> bool:
        return all(ok for _, ok, _ in self.snapshot_invariants())
