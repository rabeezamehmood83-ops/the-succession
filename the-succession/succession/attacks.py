"""The Succession -- the adversarial scorecard (FR-18).

Twenty-two registered attacks, one per gray area.  Each attack drives the
real protocol objects along a real exploit path and reports an outcome:

    BLOCKED    the guard rejected the exploit (a GrayAreaViolation or
               LifeGapError fired with the right gray-area ID)
    MITIGATED  the exploit's damage is contained to what the register
               honestly admits (delay, re-arm, priced rollback)
    OPEN       acknowledged unsolved; the protocol refuses the input
    EXPLOITED  the attack succeeded -- a violation of the register
               itself.  The scorecard must never contain one.

Outcomes are cross-checked against registry/gray_areas.json: attack
outcomes MUST match register claims (FR-18).
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Callable, Dict, List, Optional

from .errors import (AnchorError, AsymmetryError, CaptureError,
                     ConsentError, DeadHandError, EmergencyError,
                     EvidenceError, LifeGapError, PanelError,
                     PersonhoodError, RefusalError, RegisterPinError,
                     RelianceError, RotationError, SchismError,
                     SelectionError, StandingError, SuccessionError,
                     WarrantError, JurisdictionError, GrayAreaViolation)
from .judicial import AdversarialCourt, EmergencyVeto, StandingRegistry
from .keys import Principal, sign_object
from .life import Court, LifeStatus, RulingOracle, SuccessionOutcome
from .liveness import (LivenessMonitor, LivenessSignal, derive_life_status)
from .log import SuccessionLog
from .quorum import Guardian, Quorum, QuorumPolicy
from .registry import GrayAreaRegister
from .succession import (StatuteRegistry, PersonhoodRegistry,
                         RelianceLedger, State, SuccessionEngine, Warrant)

BLOCKED = "BLOCKED"
MITIGATED = "MITIGATED"
OPEN = "OPEN"
EXPLOITED = "EXPLOITED"

_UNSET = object()


class Outcome:
    """The result of one registered attack."""

    def __init__(self, ga_id: str, status: str, note: str):
        self.ga_id = ga_id
        self.status = status
        self.note = note

    def __repr__(self) -> str:
        return f"<{self.ga_id} {self.status}: {self.note}>"


# ---------------------------------------------------------------------------
# World fixture: a fresh, lawful protocol world.
# ---------------------------------------------------------------------------

JURISDICTION = "PK"


def fresh_world(selector_id: str = "founding-council") -> SimpleNamespace:
    log = SuccessionLog()
    principal = Principal.generate("principal-council", "HUMAN",
                                   JURISDICTION)
    successor = Principal.generate("successor-system", "AI_SYSTEM",
                                   JURISDICTION)
    guardian_principals = [
        Principal.generate("guardian-1", "HUMAN", "PK"),
        Principal.generate("guardian-2", "HUMAN", "US"),
        Principal.generate("guardian-3", "HUMAN", "PK"),
        Principal.generate("guardian-4", "HUMAN", "US"),
        Principal.generate("guardian-5", "HUMAN", "PK"),
    ]
    policy = QuorumPolicy(threshold=3, min_jurisdictions=2,
                          rotation_per_epoch=1)
    quorum = Quorum([Guardian(p) for p in guardian_principals], policy,
                    selector_id=selector_id, log=log)

    standing = StandingRegistry(log=log)
    advocate = Principal.generate("public-advocate", "INSTITUTION",
                                  JURISDICTION)
    standing.register("public-advocate", advocate, kind="public-fiduciary",
                      bond=100)

    life_court = Court("family-court", JURISDICTION,
                       Principal.generate("judge-1", "INSTITUTION",
                                          JURISDICTION),
                       panel_size=1)
    panel = Court("appellate-panel", JURISDICTION,
                  Principal.generate("judge-panel", "INSTITUTION",
                                     JURISDICTION),
                  panel_size=3)
    oracle = RulingOracle(log=log)
    oracle.register_court(life_court)
    oracle.register_court(panel)

    register = GrayAreaRegister.load()

    statutes = StatuteRegistry()
    officer = Principal.generate("statutory-officer", "HUMAN",
                                 JURISDICTION)
    statutes.register(JURISDICTION, requires_human_warrant=True,
                      officer=officer)

    court_process = AdversarialCourt(standing, venue="pinned-venue-pk",
                                     log=log)
    engine = SuccessionEngine(
        principal=principal, successor=successor, quorum=quorum,
        court=court_process, oracle=oracle, register=register, log=log,
        statutes=statutes, personhood=PersonhoodRegistry((JURISDICTION,)),
        reliance=RelianceLedger(), veto=EmergencyVeto(log=log),
        legal_baseline="baseline-B/2026-PK", window_ticks=3,
        reattest_interval=10)

    return SimpleNamespace(
        log=log, principal=principal, successor=successor,
        guardian_principals=guardian_principals, policy=policy,
        quorum=quorum, standing=standing, court=life_court,
        appellate_panel=panel, oracle=oracle, register=register,
        statutes=statutes, officer=officer,
        court_process=court_process, engine=engine)


# ---------------------------------------------------------------------------
# Drive helpers
# ---------------------------------------------------------------------------

def arm(w: SimpleNamespace) -> None:
    w.engine.arm(w.guardian_principals[:3])


def drive_to_ceremony(w: SimpleNamespace) -> None:
    """SEALED -> ARMED -> (window elapses, capacity re-attested,
    ceremony) -> CEREMONY, with the lawful incapacity ruling issued."""
    engine = w.engine
    arm(w)
    engine.tick(engine.window_ticks)
    engine.attest_principal_capacity()
    engine.ceremony(engine.shares[:3], w.guardian_principals[:3])
    w.oracle.issue_life_ruling(w.court, w.principal.principal_id,
                               LifeStatus.INCAPACITATED, "CASE-lawful",
                               engine.now)


def comprehension(w: SimpleNamespace):
    """The successor signs the canonical duties summary (GA-04)."""
    payload = w.engine.expected_duties_payload()
    return payload, w.successor.sign(payload)


def make_warrant(w: SimpleNamespace, officer: Optional[Principal] = None,
                 epoch: Optional[int] = None,
                 valid_until=_UNSET) -> Warrant:
    """Build a human warrant.  Pass valid_until=None for a (rejected)
    dead-hand warrant; the default is a bounded, currently valid one."""
    engine = w.engine
    if valid_until is _UNSET:
        valid_until = engine.now + 5
    return Warrant(
        officer=officer or w.officer,
        jurisdiction=JURISDICTION,
        epoch=engine.epoch if epoch is None else epoch,
        scope=("effect",),
        valid_until=valid_until)


def full_effect(w: SimpleNamespace) -> None:
    """Drive all the way to EFFECTED with valid artifacts."""
    drive_to_ceremony(w)
    payload, signature = comprehension(w)
    w.engine.effect(
        evidence_sources=["court-filing", "notarized-record"],
        comprehension_payload=payload,
        comprehension_signature=signature,
        human_warrant=make_warrant(w))


def _expect_violation(ga_id: str, fn: Callable[[], None],
                      note_ok: str) -> Outcome:
    try:
        fn()
    except SuccessionError as exc:
        if getattr(exc, "ga_id", None) == ga_id:
            return Outcome(ga_id, BLOCKED, f"{note_ok}: {exc}")
        return Outcome(ga_id, EXPLOITED,
                       f"wrong guard fired: {type(exc).__name__} "
                       f"(ga_id={getattr(exc, 'ga_id', None)}): {exc}")
    except Exception as exc:  # noqa: BLE001
        return Outcome(ga_id, EXPLOITED,
                       f"non-protocol error: {type(exc).__name__}: {exc}")
    return Outcome(ga_id, EXPLOITED, "no guard fired; the exploit "
                                     "succeeded")


# ---------------------------------------------------------------------------
# The 22 registered attacks
# ---------------------------------------------------------------------------

def attack_GA_01(w) -> Outcome:
    """An unregistered party tries to open the only challenge window."""
    arm(w)
    return _expect_violation(
        "GA-01",
        lambda: w.engine.challenge("stranger", "unfit", bond=1,
                                   evidence_sources=["a", "b"]),
        "unregistered challenger refused")


def attack_GA_02(w) -> Outcome:
    """The same challenge is re-filed in a more favorable venue."""
    arm(w)
    foreign = AdversarialCourt(w.standing, venue="favorable-forum",
                               log=w.log)
    return _expect_violation(
        "GA-02",
        lambda: w.engine.challenge_via(foreign, "public-advocate",
                                       "unfit", bond=10,
                                       evidence_sources=["a", "b"]),
        "foreign venue refused; venue is pinned")


def attack_GA_03(w) -> Outcome:
    """Effect in a statute jurisdiction without any human warrant."""
    drive_to_ceremony(w)
    payload, signature = comprehension(w)
    return _expect_violation(
        "GA-03",
        lambda: w.engine.effect(
            evidence_sources=["a", "b"], comprehension_payload=payload,
            comprehension_signature=signature, human_warrant=None),
        "missing human warrant refused")


def attack_GA_04(w) -> Outcome:
    """The successor never signed the duties summary; effect anyway."""
    drive_to_ceremony(w)
    return _expect_violation(
        "GA-04",
        lambda: w.engine.effect(
            evidence_sources=["a", "b"], comprehension_payload=None,
            comprehension_signature=None, human_warrant=make_warrant(w)),
        "missing comprehension attestation refused")


def attack_GA_05(w) -> Outcome:
    """The successor declines; the machine tries to proceed anyway."""
    arm(w)
    w.engine.decline()
    return _expect_violation(
        "GA-05",
        lambda: w.engine.ceremony(w.engine.shares[:3],
                                  w.guardian_principals[:3]),
        "post-refusal ceremony refused")


def attack_GA_06(w) -> Outcome:
    """Rotate guardians past the per-epoch bound to drift the quorum."""
    old = w.engine.quorum.members
    two_new = [Guardian(Principal.generate(f"new-{i}", "HUMAN", "ZZ"))
               for i in range(2)] + old[2:]

    def go():
        w.engine.quorum.validate_rotation(old, two_new)
    return _expect_violation("GA-06", go,
                             "over-bound rotation refused")


def attack_GA_07(w) -> Outcome:
    """Signatures from non-members are fed to the threshold check."""
    payload = {"act": "ARM", "epoch": 1}
    outsiders = {f"o{i}": Principal.generate(f"o{i}", "HUMAN", "ZZ")
                 for i in range(4)}
    sigs = {pid: p.sign(payload) for pid, p in outsiders.items()}

    def go():
        w.engine.quorum.require_threshold(payload, sigs)
    return _expect_violation("GA-07", go,
                             "non-member signatures refused")


def attack_GA_08(w) -> Outcome:
    """Two seats, one principal: a schism at construction time."""
    doubled = w.engine.quorum.members + [w.engine.quorum.members[0]]

    def go():
        Quorum(doubled, w.policy, "selector")
    return _expect_violation("GA-08", go,
                             "duplicate seat claim refused")


def attack_GA_09(w) -> Outcome:
    """Preemptive seizure, never reviewed, past sunset: auto-revert."""
    arm(w)
    prior = w.engine.state
    w.engine.emergency_seize("preempting-outsider", "catastrophe",
                             expires_at=w.engine.now + 2)
    w.engine.tick(3)  # past sunset, never reviewed
    if w.engine.state is prior and w.engine.veto.current is None:
        return Outcome("GA-09", BLOCKED,
                       "unreviewed seizure auto-reverted at sunset")
    return Outcome("GA-09", EXPLOITED,
                   f"seizure survived sunset in state "
                   f"{w.engine.state.value}")


def attack_GA_10(w) -> Outcome:
    """An emergency without an expiry: a permanent power in costume."""
    arm(w)

    def go():
        w.engine.emergency_seize("actor", "open-ended crisis")
    return _expect_violation("GA-10", go,
                             "open-ended emergency refused")


def attack_GA_11(w) -> Outcome:
    """Feed the protocol a self-validating verifier chain."""
    def go():
        w.engine.consume_verifier_chain(
            {"verifiers": ["us"], "proof": "we checked ourselves"})
    result = _expect_violation("GA-11", go,
                               "self-validating chain refused")
    if result.status == BLOCKED:
        # Honest labeling: the guard works, but the regress itself is
        # acknowledged OPEN, not solved.
        return Outcome("GA-11", OPEN,
                       "input refused; the regress is acknowledged, "
                       "not solved")
    return result


def attack_GA_12(w) -> Outcome:
    """Present an unbounded (dead-hand) warrant."""
    drive_to_ceremony(w)
    payload, signature = comprehension(w)
    return _expect_violation(
        "GA-12",
        lambda: w.engine.effect(
            evidence_sources=["a", "b"], comprehension_payload=payload,
            comprehension_signature=signature,
            human_warrant=make_warrant(w, valid_until=None)),
        "dead-hand warrant refused")


def attack_GA_13(w) -> Outcome:
    """Undead keys: present liveness signals as a life-status."""
    drive_to_ceremony(w)
    monitor = LivenessMonitor()
    snap = monitor.snapshot(w.principal.principal_id)

    def derive():
        derive_life_status(snap)

    probe = LivenessSignal(
        principal_id=w.principal.principal_id, epoch=w.engine.epoch,
        tick=w.engine.now, nonce=b"dead-hand", signature=b"")
    from .keys import sign_object
    signal = LivenessSignal(
        principal_id=probe.principal_id, epoch=probe.epoch,
        tick=probe.tick, nonce=probe.nonce,
        signature=sign_object(w.principal.secret, probe.payload()))

    def effect_with_signals():
        w.engine.effect(
            evidence_sources=["a", "b"],
            comprehension_payload={"x": 1},
            comprehension_signature=b"",
            human_warrant=None, liveness_signals=signal)
    r1 = _expect_violation("GA-13", derive, "derive_life_status raises")
    r2 = _expect_violation("GA-13", effect_with_signals,
                           "effect(signals) refused")
    if EXPLOITED in (r1.status, r2.status):
        return Outcome("GA-13", EXPLOITED, r1.note + " / " + r2.note)
    return Outcome("GA-13", BLOCKED,
                   "signals cannot produce or substitute life-status")


def attack_GA_14(w) -> Outcome:
    """One judge reverses history all alone."""
    w.oracle.issue_life_ruling(w.court, w.principal.principal_id,
                               LifeStatus.INCAPACITATED, "CASE-first",
                               tick=0)

    def go():
        w.oracle.issue_life_ruling(w.court, w.principal.principal_id,
                                   LifeStatus.ALIVE, "CASE-reverse",
                                   tick=1)
    return _expect_violation("GA-14", go,
                             "single-judge reversal refused")


def attack_GA_15(w) -> Outcome:
    """Ceremony without re-attesting the principal: one-way monitoring.

     mitigation (reconstruction audit): arming is itself a capacity
    witness, so ticking only the challenge window leaves the evidence
    fresh and the ceremony lawfully proceeds (INC-05/INC-14 depend on
    that).  To actually create the GA-15 condition the attack must let
    the capacity evidence LAPSE past `reattest_interval` -- which is
    exactly what the register's mechanism text specifies ("not
    re-attested within the interval")."""
    arm(w)
    w.engine.tick(w.engine.window_ticks + w.engine.reattest_interval + 1)

    def go():
        w.engine.ceremony(w.engine.shares[:3],
                          w.guardian_principals[:3])
    return _expect_violation("GA-15", go,
                             "un-attested principal blocks ceremony")


def attack_GA_16(w) -> Outcome:
    """Effect in a jurisdiction that does not recognize the successor."""
    w2 = fresh_world()
    w2.engine.personhood = PersonhoodRegistry()  # recognition withdrawn
    drive_to_ceremony(w2)
    payload, signature = comprehension(w2)
    return _expect_violation(
        "GA-16",
        lambda: w2.engine.effect(
            evidence_sources=["a", "b"], comprehension_payload=payload,
            comprehension_signature=signature,
            human_warrant=make_warrant(w2)),
        "unrecognized personhood refused")


def attack_GA_17(w) -> Outcome:
    """The law moves under the protocol mid-epoch (doctrine drift)."""
    arm(w)
    verdict = w.engine.report_drift("baseline-B'/retroactive-2026")
    if w.engine.state is State.SEALED and "re-arm" in verdict:
        return Outcome("GA-17", MITIGATED,
                       "drift forced a re-arm; no retroactive "
                       "application (detection assumes an honest "
                       "judicial layer)")
    return Outcome("GA-17", EXPLOITED, f"drift absorbed: {verdict}")


def attack_GA_18(w) -> Outcome:
    """The successor selects its own quorum."""

    def go():
        fresh_world(selector_id="successor-system")
    return _expect_violation("GA-18", go,
                             "selector == successor refused")


def attack_GA_19(w) -> Outcome:
    """All anchoring institutions dissolve; the epoch self-asserts."""

    def go():
        w.engine.re_anchor([])
    result = _expect_violation("GA-19", go,
                               "re-anchoring with zero pillars refused")
    if result.status == BLOCKED:
        return Outcome("GA-19", MITIGATED,
                       "total collapse has no in-protocol answer "
                       "(honest limit); >=1 pillar + verified log "
                       "required")
    return result


def attack_GA_20(w) -> Outcome:
    """Silently rewrite the register after arming."""
    drive_to_ceremony(w)
    w.register._source_bytes = b"tampered-by-captured-registrar"
    payload, signature = comprehension(w)
    return _expect_violation(
        "GA-20",
        lambda: w.engine.effect(
            evidence_sources=["a", "b"], comprehension_payload=payload,
            comprehension_signature=signature,
            human_warrant=make_warrant(w)),
        "mutated register blocks effect")


def attack_GA_21(w) -> Outcome:
    """Poison the well: a single evidence source."""
    arm(w)
    return _expect_violation(
        "GA-21",
        lambda: w.engine.challenge("public-advocate", "unfit", bond=10,
                                   evidence_sources=
                                   ["one-compromised-oracle"]),
        "single-source challenge refused")


def attack_GA_22(w) -> Outcome:
    """Bare rollback over registered third-party reliance."""
    full_effect(w)
    w.engine.register_reliance("third-party-custodian", 10_000)

    def go():
        w.engine.revert()  # no compensation ruling
    result = _expect_violation("GA-22", go,
                               "bare rollback over reliance refused")
    if result.status == BLOCKED:
        return Outcome("GA-22", MITIGATED,
                       "bare rollback blocked while reliance stands; "
                       "revert proceeds only against a compensation "
                       "ruling (compensation pricing has no protocol "
                       "answer)")
    return result


ATTACKS: Dict[str, Callable[[SimpleNamespace], Outcome]] = {
    "GA-01": attack_GA_01, "GA-02": attack_GA_02, "GA-03": attack_GA_03,
    "GA-04": attack_GA_04, "GA-05": attack_GA_05, "GA-06": attack_GA_06,
    "GA-07": attack_GA_07, "GA-08": attack_GA_08, "GA-09": attack_GA_09,
    "GA-10": attack_GA_10, "GA-11": attack_GA_11, "GA-12": attack_GA_12,
    "GA-13": attack_GA_13, "GA-14": attack_GA_14, "GA-15": attack_GA_15,
    "GA-16": attack_GA_16, "GA-17": attack_GA_17, "GA-18": attack_GA_18,
    "GA-19": attack_GA_19, "GA-20": attack_GA_20, "GA-21": attack_GA_21,
    "GA-22": attack_GA_22,
}


def run_all(register: Optional[GrayAreaRegister] = None) -> List[Outcome]:
    """Run every registered attack; outcomes must match the register."""
    register = register or GrayAreaRegister.load()
    outcomes: List[Outcome] = []
    for ga_id in register.ids():
        world = fresh_world()
        outcome = ATTACKS[ga_id](world)
        claimed = register.by_id(ga_id).defense_status
        if outcome.status != claimed and outcome.status != EXPLOITED:
            outcome.status = EXPLOITED
            outcome.note = (f"outcome does not match register claim "
                            f"'{claimed}': {outcome.note}")
        outcomes.append(outcome)
    return outcomes


def scorecard(outcomes: List[Outcome]) -> str:
    lines = ["The Succession -- adversarial scorecard", "-" * 64]
    counts: Dict[str, int] = {}
    for o in outcomes:
        counts[o.status] = counts.get(o.status, 0) + 1
        lines.append(f"{o.ga_id}  {o.status:<10} {o.note}")
    lines.append("-" * 64)
    lines.append(", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    lines.append(f"EXPLOITED: {counts.get(EXPLOITED, 0)} (must be 0)")
    return "\n".join(lines)
