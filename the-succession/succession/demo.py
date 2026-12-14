"""The Succession -- runnable walkthrough.

Run with:  python3 -m succession.demo

Chapters:
    I.    Arm the succession (notice, threshold signatures, pinned digests)
    II.   The challenge window (standing, bond, multi-source evidence)
    III.  The ceremony (Shamir reconstruction against the commitment)
    IV.   The emergency overlay (seizure, sunset, auto-revert -- GA-09)
    V.    Undead keys (Theorem 1 as code -- GA-13)
    VI.   The lawful path, end to end
    VII.  The adversarial scorecard (22 attacks, none exploited)

Every chapter runs the real protocol objects.  CI runs this file; a
failure here is a failure of the corpus.
"""

from __future__ import annotations

import sys

from .attacks import (BLOCKED, EXPLOITED, arm, comprehension, fresh_world,
                      full_effect, make_warrant, run_all, scorecard)
from .errors import LifeGapError
from .life import LifeStatus, SuccessionOutcome
from .liveness import LivenessMonitor, LivenessSignal, derive_life_status
from .keys import sign_object
from .succession import State


def chapter(title: str) -> None:
    print()
    print("=" * 64)
    print(title)
    print("=" * 64)


def demo() -> int:
    chapter("I. ARM The Succession")
    w = fresh_world()
    engine = w.engine
    digest = engine.arm(w.guardian_principals[:3])
    print(f"notice digest      : {str(digest)[:24]}...")
    print(f"quorum root        : {engine.quorum.quorum_root()[:24]}...")
    print(f"register pinned    : {len(engine.register.areas)} gray areas "
          f"(digest {engine._pinned_register_digest[:16]}...)")
    print(f"key commitment     : {engine._key_commitment[:24]}... "
          f"(threshold Shamir shares minted: {len(engine.shares)})")
    print(f"baseline (GA-17)   : {engine.legal_baseline}")
    print(f"state              : {engine.state.value}")

    chapter("II. THE CHALLENGE WINDOW (GA-01 / GA-02 / GA-21)")
    try:
        engine.challenge("stranger", "unfit", bond=1,
                         evidence_sources=["s1", "s2"])
    except Exception as exc:  # noqa: BLE001
        print(f"refused: {type(exc).__name__} (ga_id={exc.ga_id})")
    w2 = fresh_world()
    arm(w2)
    w2.engine.challenge("public-advocate", "successor unfit", bond=10,
                        evidence_sources=["medical-registry",
                                          "court-record"])
    print(f"a registered challenger filed with 2 evidence sources -> "
          f"{w2.engine.state.value}")
    w2.engine.resolve_challenge(w2.court, {"id": 1},
                                SuccessionOutcome.PROCEED,
                                reasoning_digest="challenge dismissed",
                                judges=["j1", "j2", "j3"])
    print(f"resolved by a panel of 3 -> {w2.engine.state.value}")

    chapter("III. THE CEREMONY (FR-3, GA-15)")
    engine.tick(engine.window_ticks)
    engine.attest_principal_capacity()
    key = engine.ceremony(engine.shares[:3], w.guardian_principals[:3])
    print(f"key reconstructed from 3 of {len(engine.shares)} shares: "
          f"{key.hex()[:24]}... matches the published commitment")
    print(f"state: {engine.state.value}")

    chapter("IV. THE EMERGENCY OVERLAY (GA-09 / GA-10)")
    w3 = fresh_world()
    arm(w3)
    prior = w3.engine.state
    w3.engine.emergency_seize("preempting-outsider", "catastrophe",
                              expires_at=w3.engine.now + 2)
    print(f"seizure registered at tick {w3.engine.now}; expiry tick "
          f"{w3.engine.now + 2}; unreviewed...")
    w3.engine.tick(3)
    print(f"after sunset: state {w3.engine.state.value} "
          f"(auto-reverted from {prior.value}); veto voided: "
          f"{w3.engine.veto.current is None}")

    chapter("V. UNDEAD KEYS -- THEOREM 1 AS CODE (GA-13)")
    monitor = LivenessMonitor()
    snap = monitor.snapshot(w.principal.principal_id)
    print("the principal's keys are silent. Is the principal dead?")
    try:
        derive_life_status(snap)
    except LifeGapError as exc:
        print(f"the protocol refuses to answer ({exc.ga_id})")
    print("liveness is cryptographic. life is legal.")

    chapter("VI. THE LAWFUL PATH, END TO END")
    w4 = fresh_world()
    full_effect(w4)
    engine4 = w4.engine
    print(f"SEALED -> ARMED -> CEREMONY -> EFFECTED "
          f"(status="
          f"{engine4.oracle.life_status('principal-council').value}, "
          f"state={engine4.state.value})")
    print(f"log: {len(engine4.log)} chained events, "
          f"verify={engine4.log.verify()}")

    chapter("VII. THE ADVERSARIAL SCORECARD (FR-18)")
    results = run_all(engine4.register)
    print(scorecard(results))
    exploited = [r for r in results if r.status == EXPLOITED]
    print()
    if exploited:
        print(f"FAIL: {len(exploited)} attack(s) exploited")
        return 1
    print("PASS: no attack exploited; outcomes match register claims")
    return 0


if __name__ == "__main__":
    sys.exit(demo())
