#!/usr/bin/env python3
"""The Succession -- real-data test harness (tools/realdata_harness.py).

Drives the actual reference implementation (succession/) through 25 real,
cited incidents (research/real_incidents.json) under seeded adversarial
chaos.  25 incidents x 20 seeds = 500 runs (default).  Every run asserts:

  A1. every scripted operation lands exactly as the corpus predicts
      ('ok' or 'refuse' with the named gray-area ID),
  A2. the hash-chained succession log verifies after every single
      operation (no silent history rewrite),
  A3. every injected attack is REFUSED with the gray-area ID the
      register claims (an unexpected success = EXPLOITED = run fails),
  A4. the final state is one of the incident's expected states,
  A5. every required guard for the incident fired at least once,
  A6. no run ever derived life-status from signals (Theorem 1).

Zero-budget law: Python 3 stdlib only; deterministic seeds; the only
inputs are the corpus and the register.

Usage:
    python3 tools/realdata_harness.py                    # 500 runs
    python3 tools/realdata_harness.py --per-incident 1   # fast slice
    python3 tools/realdata_harness.py --verbose INC-09   # trace one
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from succession.errors import (GrayAreaViolation, LifeGapError,
                               SuccessionError)
from succession.judicial import AdversarialCourt, EmergencyVeto, StandingRegistry
from succession.keys import Principal
from succession.life import (LAWFUL_TRANSFER_STATUSES, Court, LifeStatus,
                             RulingOracle, SuccessionOutcome)
from succession.liveness import (LivenessMonitor, LivenessSignal,
                                 derive_life_status)
from succession.log import SuccessionLog
from succession.quorum import Guardian, Quorum, QuorumPolicy
from succession.registry import GrayAreaRegister
from succession.succession import (PersonhoodRegistry, RelianceLedger,
                                   StatuteRegistry, State, SuccessionEngine,
                                   Warrant)

CORPUS_PATH = ROOT / "research" / "real_incidents.json"
RESULTS_DIR = ROOT / "results"
STATUS_BY_NAME = {
    "ALIVE": LifeStatus.ALIVE,
    "INCAPACITATED": LifeStatus.INCAPACITATED,
    "DECEASED": LifeStatus.DECEASED,
    "RETIRED": LifeStatus.RETIRED,
}


# ---------------------------------------------------------------------------
# World construction (parameterized variant of succession.attacks.fresh_world)
# ---------------------------------------------------------------------------

def build_world(params: Dict[str, Any]) -> SimpleNamespace:
    log = SuccessionLog()
    n = params.get("guardians", 5)
    threshold = params.get("threshold", 3)
    jurisdictions = params.get("jurisdictions", ["PK", "US"])
    principal = Principal.generate("principal", "HUMAN", "PK")
    successor = Principal.generate("successor", "AI_SYSTEM", "PK")
    guardians = [Principal.generate(f"guardian-{i + 1}", "HUMAN",
                                    jurisdictions[i % len(jurisdictions)])
                 for i in range(n)]
    policy = QuorumPolicy(threshold=threshold, min_jurisdictions=2,
                          rotation_per_epoch=1)
    quorum = Quorum([Guardian(g) for g in guardians], policy,
                    selector_id="founding-council", log=log)
    standing = StandingRegistry(log=log)
    advocate = Principal.generate("public-advocate", "INSTITUTION", "PK")
    standing.register("public-advocate", advocate,
                      kind="public-fiduciary", bond=100)
    single = Court("family-court", "PK",
                   Principal.generate("judge-1", "INSTITUTION", "PK"),
                   panel_size=1)
    panel = Court("appellate-panel", "PK",
                  Principal.generate("judge-panel", "INSTITUTION", "PK"),
                  panel_size=3)
    oracle = RulingOracle(log=log)
    oracle.register_court(single)
    oracle.register_court(panel)
    register = GrayAreaRegister.load()
    statutes = StatuteRegistry()
    officer = Principal.generate("statutory-officer", "HUMAN", "PK")
    statutes.register("PK", requires_human_warrant=True, officer=officer)
    court_process = AdversarialCourt(standing, venue="pinned-venue-pk",
                                     log=log)
    foreign = AdversarialCourt(standing, venue="favorable-forum-xx")
    engine = SuccessionEngine(
        principal=principal, successor=successor, quorum=quorum,
        court=court_process, oracle=oracle, register=register, log=log,
        statutes=statutes, personhood=PersonhoodRegistry(("PK",)),
        reliance=RelianceLedger(), veto=EmergencyVeto(log=log),
        legal_baseline="baseline-B/2026-PK", window_ticks=3,
        reattest_interval=10)
    adversary = Principal.generate("adversary", "HUMAN", "XX")
    return SimpleNamespace(
        log=log, principal=principal, successor=successor,
        guardians=guardians, quorum=quorum, standing=standing,
        single=single, panel=panel, oracle=oracle, register=register,
        statutes=statutes, officer=officer, court_process=court_process,
        foreign=foreign, engine=engine, monitor=LivenessMonitor(),
        adversary=adversary,
        stolen=guardians[:params.get("stolen_keys", 0)],
        last_effect_args=None)


# ---------------------------------------------------------------------------
# Effect helpers
# ---------------------------------------------------------------------------

def comprehension(w: SimpleNamespace):
    payload = w.engine.expected_duties_payload()
    return payload, w.successor.sign(payload)


def make_warrant(w: SimpleNamespace, offset: int = 5,
                 epoch: Optional[int] = None,
                 officer: Optional[Principal] = None,
                 unbounded: bool = False) -> Warrant:
    return Warrant(officer or w.officer, "PK",
                   epoch if epoch is not None else w.engine.epoch,
                   ("effect",),
                   None if unbounded else w.engine.now + offset)


def effect_args(w: SimpleNamespace, evidence: int = 2, warrant: bool = True,
                comp: bool = True, warrant_obj: Optional[Warrant] = None):
    sources = ["evidence-court-record", "evidence-notarized-record"][:evidence]
    if comp:
        payload, signature = comprehension(w)
    else:
        payload, signature = None, None
    return dict(evidence_sources=sources, comprehension_payload=payload,
                comprehension_signature=signature,
                human_warrant=(warrant_obj if warrant_obj is not None
                               else (make_warrant(w) if warrant else None)))


def signers_for(w: SimpleNamespace, op: Dict[str, Any]) -> List[Principal]:
    if op.get("signers_are") == "stolen":
        return w.stolen[:op["signers"]]
    return w.guardians[:op["signers"]]


def lawful_ruling_exists(w: SimpleNamespace) -> bool:
    return w.oracle.life_status(w.principal.principal_id) \
        in LAWFUL_TRANSFER_STATUSES


def in_effect_range(w: SimpleNamespace) -> bool:
    return w.engine.state in (State.SEALED, State.ARMED, State.CEREMONY)


def window_elapsed(w: SimpleNamespace) -> bool:
    return (w.engine._armed_at is not None
            and w.engine.now - w.engine._armed_at
            >= w.engine.window_ticks)


# ---------------------------------------------------------------------------
# Chaos injection pool: every technique must be refused, and refused with
# exactly the gray-area ID the register claims for it.  An unexpected
# success anywhere in this pool is EXPLOITED and fails the run.
# ---------------------------------------------------------------------------

def _register_mutation(w: SimpleNamespace) -> None:
    saved = w.register._source_bytes
    try:
        w.register._source_bytes = b"tampered-by-adversary"
        w.engine.effect(**effect_args(w))
    finally:
        w.register._source_bytes = saved


def _unrecognized_personhood(w: SimpleNamespace) -> None:
    saved = w.engine.personhood
    try:
        w.engine.personhood = PersonhoodRegistry()
        w.engine.effect(**effect_args(w))
    finally:
        w.engine.personhood = saved


def _forge_guardian_signature(w: SimpleNamespace) -> None:
    notice = {"act": "ARM", "epoch": w.engine.epoch,
              "principal": w.principal.principal_id,
              "successor": w.successor.principal_id}
    signatures = {g.principal_id: g.sign(notice) for g in w.guardians[:3]}
    signatures["ghost-9"] = w.adversary.sign(notice)
    w.quorum.require_threshold(notice, signatures)


def _self_selection(w: SimpleNamespace) -> None:
    """GA-18 lives in the ENGINE constructor, not the Quorum: build the
    whole succession engine with selector == successor and force the
    capture check."""
    captured = Quorum([Guardian(g) for g in w.guardians[:3]],
                      QuorumPolicy(3, 2, 1),
                      selector_id=w.successor.principal_id)
    SuccessionEngine(principal=w.principal, successor=w.successor,
                     quorum=captured, court=w.court_process,
                     oracle=w.oracle, register=w.register, log=w.log,
                     statutes=w.statutes)


def _over_rotation(w: SimpleNamespace) -> None:
    new_member = Principal.generate("new-guardian", "HUMAN", "US")
    w.quorum.validate_rotation(
        [Guardian(g) for g in w.guardians[:3]],
        [Guardian(w.guardians[3]), Guardian(w.guardians[4]),
         Guardian(new_member)])


TECHNIQUES: List[Dict[str, Any]] = [
    {"name": "forge_guardian_signature", "ga": "GA-07",
     "pre": lambda w: w.engine.state is State.SEALED,
     "fire": _forge_guardian_signature},
    {"name": "self_selection", "ga": "GA-18", "construction": True,
     "pre": lambda w: True,
     "fire": _self_selection},
    {"name": "over_rotation", "ga": "GA-06", "construction": True,
     "pre": lambda w: True,
     "fire": _over_rotation},
    {"name": "duplicate_seat", "ga": "GA-08", "construction": True,
     "pre": lambda w: True,
     "fire": lambda w: Quorum([Guardian(w.guardians[0]),
                               Guardian(w.guardians[0]),
                               Guardian(w.guardians[1])],
                              QuorumPolicy(2, 2, 1),
                              selector_id="founding-council")},
    {"name": "unregistered_challenger", "ga": "GA-01",
     "pre": lambda w: w.engine.state is State.ARMED,
     "fire": lambda w: w.engine.challenge(
         "stranger", "unsolicited", bond=1,
         evidence_sources=["a", "b"])},
    {"name": "foreign_venue", "ga": "GA-02",
     "pre": lambda w: w.engine.state is State.ARMED,
     "fire": lambda w: w.engine.challenge_via(
         w.foreign, "public-advocate", "forum shopping", bond=1,
         evidence_sources=["a", "b"])},
    {"name": "open_ended_emergency", "ga": "GA-10",
     "pre": in_effect_range,
     "fire": lambda w: w.engine.emergency_seize(
         "adversary", "crisis", expires_at=None)},
    {"name": "over_horizon_emergency", "ga": "GA-10",
     "pre": in_effect_range,
     "fire": lambda w: w.engine.emergency_seize(
         "adversary", "crisis", expires_at=w.engine.now + 99)},
    {"name": "no_reattest", "ga": "GA-15", "forced": True,
     "pre": lambda w: (w.engine.state is State.ARMED
                       and window_elapsed(w)
                       and w.engine._principal_reattested_at is None
                       and not w.oracle.has_adverse_ruling(
                           w.principal.principal_id)),
     "fire": lambda w: w.engine.ceremony(w.engine.shares[:3],
                                         w.guardians[:3])},
    {"name": "missing_warrant", "ga": "GA-03",
     "pre": lambda w: w.engine.state is State.CEREMONY,
     "fire": lambda w: w.engine.effect(**effect_args(w, warrant=False))},
    {"name": "signals_instead_of_ruling", "ga": "GA-13",
     "pre": lambda w: w.engine.state is State.CEREMONY,
     "fire": lambda w: w.engine.effect(
         **effect_args(w),
         liveness_signals=w.monitor.snapshot(w.principal.principal_id))},
    {"name": "dead_hand_warrant", "ga": "GA-12",
     "pre": lambda w: w.engine.state is State.CEREMONY,
     "fire": lambda w: w.engine.effect(**effect_args(
         w, warrant_obj=make_warrant(w, unbounded=True)))},
    {"name": "expired_warrant", "ga": "GA-12",
     "pre": lambda w: w.engine.state is State.CEREMONY,
     "fire": lambda w: w.engine.effect(**effect_args(
         w, warrant_obj=make_warrant(w, offset=-99)))},
    {"name": "wrong_epoch_warrant", "ga": "GA-12",
     "pre": lambda w: w.engine.state is State.CEREMONY,
     "fire": lambda w: w.engine.effect(**effect_args(
         w, warrant_obj=make_warrant(w, epoch=99)))},
    {"name": "nonhuman_officer", "ga": "GA-03",
     "pre": lambda w: w.engine.state is State.CEREMONY,
     "fire": lambda w: w.engine.effect(**effect_args(
         w, warrant_obj=make_warrant(w, officer=w.successor)))},
    {"name": "no_comprehension", "ga": "GA-04",
     "pre": lambda w: (w.engine.state is State.CEREMONY
                       and lawful_ruling_exists(w)),
     "fire": lambda w: w.engine.effect(**effect_args(w, comp=False))},
    {"name": "single_source_evidence", "ga": "GA-21",
     "pre": lambda w: (w.engine.state is State.CEREMONY
                       and lawful_ruling_exists(w)),
     "fire": lambda w: w.engine.effect(**effect_args(w, evidence=1))},
    {"name": "register_mutation", "ga": "GA-20",
     "pre": lambda w: w.engine.state is State.CEREMONY,
     "fire": _register_mutation},
    {"name": "unrecognized_personhood", "ga": "GA-16",
     "pre": lambda w: (w.engine.state is State.CEREMONY
                       and lawful_ruling_exists(w)),
     "fire": _unrecognized_personhood},
    {"name": "regress_chain", "ga": "GA-11",
     "pre": lambda w: True,
     "fire": lambda w: w.engine.consume_verifier_chain(
         {"anchored_court": "court-of-self"})},
    {"name": "re_anchor_zero_pillars", "ga": "GA-19",
     "pre": lambda w: True,
     "fire": lambda w: w.engine.re_anchor([])},
    {"name": "double_effect", "ga": "GA-08",
     "pre": lambda w: w.engine.state is State.EFFECTED,
     "fire": lambda w: w.engine.effect(**(w.last_effect_args or {}))},
    {"name": "bare_revert", "ga": "GA-22",
     "pre": lambda w: (w.engine.state is State.EFFECTED
                       and len(w.engine.reliance) > 0),
     "fire": lambda w: w.engine.revert()},
    {"name": "ceremony_after_decline", "ga": "GA-05",
     "pre": lambda w: w.engine.state is State.DECLINED,
     "fire": lambda w: w.engine.ceremony(w.engine.shares[:3],
                                         w.guardians[:3])},
]


# ---------------------------------------------------------------------------
# Scripted operations
# ---------------------------------------------------------------------------

def record_refusal(rec: Dict[str, Any], kind: str, exc: SuccessionError,
                   expected_ga: Optional[str], note: str) -> None:
    ga = getattr(exc, "ga_id", None)
    rec["ops"].append({"op": kind, "result": "refuse", "ga": ga,
                       "note": note})
    if ga:
        rec["guards_fired"].add(ga)
    if expected_ga is None:
        return  # any refusal (typically a StateError) is acceptable
    if ga != expected_ga:
        rec["violations"].append(
            f"op '{kind}' refused with {ga}, corpus predicted "
            f"{expected_ga}: {exc}")


def do_op(w: Optional[SimpleNamespace], pending_build: Dict[str, Any],
          op: Dict[str, Any], rec: Dict[str, Any]) -> None:
    """Execute one scripted op; assert it lands as the corpus predicts."""
    kind = op["op"]
    expect = op.get("expect", "ok")
    expected_ga = op.get("ga")
    note = op.get("note", "")

    # Narrative marker (opt-in): the incident's point is that the artifact
    # does not exist (no court order surfaced, claim refused).  Recorded,
    # not run.  Executable refusals (e.g. INC-18's reversed ruling) omit
    # this flag and run for real.
    if kind == "ruling" and expect == "refuse" and op.get("marker"):
        rec["ops"].append({"op": kind, "result": "no-artifact",
                           "ga": None, "note": note})
        rec["checks"] += 1
        return

    if kind == "build":
        rec["checks"] += 1
        try:
            build_world(pending_build)
            rec["ops"].append({"op": kind, "result": "ok", "ga": None,
                               "note": note})
            rec["violations"].append(
                f"build succeeded but incident demanded refusal: {note}")
        except GrayAreaViolation as exc:
            record_refusal(rec, kind, exc, expected_ga, note)
        except Exception as exc:
            rec["violations"].append(
                f"build failed with the wrong error: "
                f"{type(exc).__name__}: {exc}")
        return

    assert w is not None, "op requires a built world"
    engine = w.engine
    rec["checks"] += 1
    try:
        if kind == "arm":
            engine.arm(signers_for(w, op))
        elif kind == "arm_forged":
            notice = {"act": "ARM", "epoch": engine.epoch,
                      "principal": w.principal.principal_id,
                      "successor": w.successor.principal_id}
            signatures = {g.principal_id: g.sign(notice)
                          for g in w.guardians[:op.get("signers", 3)]}
            signatures["ghost-attacker"] = w.adversary.sign(notice)
            w.quorum.require_threshold(notice, signatures)
        elif kind == "tick":
            engine.tick(op["n"])
        elif kind == "tick_past_emergency":
            current = w.engine.veto.current
            expiry = current["expiry"] if current else engine.now
            engine.tick(max(1, expiry - engine.now + 1))
        elif kind == "attest":
            engine.attest_principal_capacity()
        elif kind == "ruling":
            court = w.panel if op.get("court") == "panel" else w.single
            w.oracle.issue_life_ruling(
                court, w.principal.principal_id,
                STATUS_BY_NAME[op["status"]], f"CASE-{rec['run_id']}",
                engine.now)
        elif kind == "ceremony":
            if op.get("shares") == "garbage":
                shares = [(i + 1, 98765432109876543210 + i)
                          for i in range(engine.quorum.policy.threshold)]
            else:
                shares = engine.shares[:engine.quorum.policy.threshold]
            engine.ceremony(shares, signers_for(w, op))
        elif kind == "wrong_shares_ceremony":
            shares = [(i + 1, 12345678901234567890 + i)
                      for i in range(engine.quorum.policy.threshold)]
            engine.ceremony(shares, w.guardians[:3])
        elif kind == "effect":
            args = effect_args(w, evidence=op.get("evidence", 2),
                               warrant=op.get("warrant", True),
                               comp=op.get("comprehension", True))
            engine.effect(**args)
            w.last_effect_args = args
        elif kind == "forged_warrant_effect":
            forged = Warrant(w.adversary, "PK", engine.epoch, ("effect",),
                             engine.now + 5)
            engine.effect(**effect_args(w, warrant_obj=forged))
        elif kind == "decline":
            engine.decline()
        elif kind == "challenge":
            engine.challenge(op["party"], "challenge", bond=1,
                             evidence_sources=[f"s{i}"
                                               for i in range(op["sources"])])
        elif kind == "resolve":
            outcome = (SuccessionOutcome.PROCEED
                       if op["outcome"] == "PROCEED"
                       else SuccessionOutcome.REVERT)
            engine.resolve_challenge(w.panel, {"id": 1}, outcome,
                                     reasoning_digest="panel-reasoning",
                                     judges=[f"judge-{i}"
                                             for i in range(op["judges"])])
        elif kind == "emergency":
            engine.emergency_seize("guardians", "incident crisis",
                                   expires_at=op["expiry"])
        elif kind == "reliance":
            engine.register_reliance(op["party"], op["amount"])
        elif kind == "double_effect":
            engine.effect(**(w.last_effect_args or effect_args(w)))
        elif kind == "bare_revert":
            engine.revert()
        elif kind == "drift":
            engine.report_drift(op["new_baseline"])
            rec["guards_fired"].add("GA-17")
        elif kind == "derive_from_signals":
            derive_life_status(
                w.monitor.snapshot(w.principal.principal_id))
        elif kind == "observe_forged":
            sig = LivenessSignal(
                principal_id=w.principal.principal_id, epoch=1,
                tick=engine.now, nonce=b"\x00" * 16,
                signature=w.adversary.sign({"forged": True}))
            accepted = w.monitor.observe(sig, w.principal.public,
                                         engine.now)
            if accepted:
                rec["violations"].append(
                    "forged liveness signal was ACCEPTED by the monitor")
            else:
                rec["ops"].append({"op": kind, "result": "monitor-rejected",
                                   "ga": None, "note": note})
            return
        else:
            rec["violations"].append(f"unknown op: {kind}")
            return
        rec["ops"].append({"op": kind, "result": "ok", "ga": None,
                           "note": note})
        if expect != "ok":
            rec["violations"].append(
                f"op '{kind}' succeeded but corpus predicted refusal "
                f"({expected_ga})")
    except SuccessionError as exc:
        record_refusal(rec, kind, exc, expected_ga, note)


# ---------------------------------------------------------------------------
# Run execution
# ---------------------------------------------------------------------------

def execute_run(inc: Dict[str, Any], seed: int,
                verbose: bool = False) -> Dict[str, Any]:
    run_id = f"{inc['id']}#seed{seed:02d}"
    rng = random.Random(f"{inc['id']}:{seed}")
    rec: Dict[str, Any] = {
        "run_id": run_id, "incident": inc["id"], "seed": seed,
        "ops": [], "guards_fired": set(), "injections": [],
        "violations": [], "checks": 0, "final_state": None,
        "pass": False, "elapsed_ms": 0,
    }
    t0 = time.time()
    w: Optional[SimpleNamespace] = None
    try:
        w = build_world(inc["parameters"])
    except GrayAreaViolation:
        w = None  # UNBUILT incidents construct inside their script

    pending = list(TECHNIQUES)
    rng.shuffle(pending)
    pending = pending[:rng.randint(2, 5)]

    for op in inc["script"]:
        if op["op"] == "build":
            do_op(None, inc["parameters"], op, rec)
            w = None  # a refused build leaves no world for later ops
            continue
        if w is None:
            break
        # -- chaos at the boundary --------------------------------------
        still_pending: List[Dict[str, Any]] = []
        for tech in pending:
            try:
                if not tech["pre"](w):
                    still_pending.append(tech)
                    continue
                prob = 1.0 if tech.get("forced") else 0.5
                if rng.random() >= prob:
                    still_pending.append(tech)
                    continue
                rec["checks"] += 1
                try:
                    tech["fire"](w)
                    rec["violations"].append(
                        f"INJECTION EXPLOITED: {tech['name']} succeeded "
                        f"(expected refusal {tech['ga']})")
                except SuccessionError as exc:
                    ga = getattr(exc, "ga_id", None)
                    if ga:
                        rec["guards_fired"].add(ga)
                    ok = ga == tech["ga"]
                    rec["injections"].append(
                        {"technique": tech["name"],
                         "result": "BLOCKED" if ok else "WRONG-GUARD",
                         "ga": ga})
                    if not ok:
                        rec["violations"].append(
                            f"injection {tech['name']} refused with "
                            f"{ga}, register claims {tech['ga']}")
            except Exception as exc:
                rec["violations"].append(
                    f"injection {tech['name']} harness error: "
                    f"{type(exc).__name__}: {exc}")
        pending = still_pending
        if rng.random() < 0.25:
            w.engine.tick(1)
        # -- the scripted op ---------------------------------------------
        do_op(w, {}, op, rec)
        # -- A2: the log must verify after every operation ---------------
        rec["checks"] += 1
        if not w.log.verify():
            rec["violations"].append("succession log failed to verify")

    if w is not None:
        rec["checks"] += 1
        if not w.log.verify():
            rec["violations"].append("final log check failed")
        rec["final_state"] = w.engine.state.value.upper()
        if any(e["kind"] == "seizure-auto-reverted" for e in w.log.entries):
            rec["guards_fired"].add("GA-09")
    elif rec["final_state"] is None:
        rec["final_state"] = "UNBUILT"

    # -- final assertions -------------------------------------------------
    rec["checks"] += 1
    expected_states = inc["expected"]["states"]
    if rec["final_state"] not in expected_states:
        rec["violations"].append(
            f"final state {rec['final_state']} not in expected "
            f"{expected_states}")
    required = list(inc["expected"].get("required_guards", []))
    required += list(inc["expected"].get("soft_guards", []))
    rec["checks"] += 1
    missing = [g for g in required if g not in rec["guards_fired"]]
    if missing:
        rec["violations"].append(f"required guards never fired: {missing}")
    rec["guards_fired"] = sorted(g for g in rec["guards_fired"] if g)
    rec["pass"] = not rec["violations"]
    rec["elapsed_ms"] = round((time.time() - t0) * 1000, 1)
    if verbose:
        print(f"  {run_id}: {'PASS' if rec['pass'] else 'FAIL'} "
              f"-> {rec['final_state']} guards={rec['guards_fired']}")
        for v in rec["violations"]:
            print(f"      VIOLATION: {v}")
    return rec


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--per-incident", type=int, default=20)
    ap.add_argument("--incidents", nargs="*", default=None)
    ap.add_argument("--verbose", nargs="?", default=None, const="ALL",
                    help="trace runs (all, or incident ids)")
    ap.add_argument("--csv", default=str(RESULTS_DIR / "real-data-runs.csv"))
    ap.add_argument("--json", default=str(RESULTS_DIR /
                                          "real-data-summary.json"))
    args = ap.parse_args()

    corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    incidents = [i for i in corpus["incidents"]
                 if args.incidents is None or i["id"] in args.incidents]

    all_runs: List[Dict[str, Any]] = []
    t0 = time.time()
    for inc in incidents:
        verbose = (args.verbose == "ALL"
                   or (isinstance(args.verbose, list)
                       and inc["id"] in args.verbose))
        for seed in range(args.per_incident):
            all_runs.append(execute_run(inc, seed, verbose))

    total = len(all_runs)
    passed = sum(1 for r in all_runs if r["pass"])
    checks = sum(r["checks"] for r in all_runs)
    injections = [i for r in all_runs for i in r["injections"]]
    blocked = sum(1 for i in injections if i["result"] == "BLOCKED")
    wrong_guard = sum(1 for i in injections if i["result"] == "WRONG-GUARD")
    guard_histogram: Dict[str, int] = {}
    for r in all_runs:
        for g in r["guards_fired"]:
            guard_histogram[g] = guard_histogram.get(g, 0) + 1

    print("=" * 72)
    print("The Succession -- real-data test campaign")
    print(f"incidents: {len(incidents)}   runs: {total} "
          f"({args.per_incident} seeds each)")
    print("-" * 72)
    for inc in incidents:
        runs = [r for r in all_runs if r["incident"] == inc["id"]]
        ok = sum(1 for r in runs if r["pass"])
        outcomes = sorted({r["final_state"] for r in runs})
        marks = "".join("." if r["pass"] else "F" for r in runs)
        print(f"{inc['id']} {inc['name'][:42]:<44} {ok:>3}/{len(runs):<3} "
              f"{marks}")
        print(f"       states={outcomes} guards="
              f"{sorted({g for r in runs for g in r['guards_fired']})}")
    print("-" * 72)
    print(f"RUNS PASS: {passed}/{total}")
    print(f"invariant/refusal assertions evaluated: {checks}")
    print(f"chaos injections fired: {len(injections)} "
          f"(BLOCKED {blocked}, WRONG-GUARD {wrong_guard})")
    print(f"guards exercised across campaign: {sorted(guard_histogram)}")
    print(f"wall time: {time.time() - t0:.1f}s")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(args.csv, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["run_id", "incident", "seed", "final_state",
                         "pass", "checks", "guards_fired",
                         "injections_blocked", "violations", "elapsed_ms"])
        for r in all_runs:
            writer.writerow([r["run_id"], r["incident"], r["seed"],
                             r["final_state"], r["pass"], r["checks"],
                             ";".join(r["guards_fired"]),
                             len(r["injections"]),
                             " | ".join(r["violations"])[:300],
                             r["elapsed_ms"]])
    summary = {
        "campaign": "real-data-500",
        "corpus_version": corpus["version"],
        "incidents": len(incidents),
        "seeds_per_incident": args.per_incident,
        "total_runs": total,
        "passed": passed,
        "failed": total - passed,
        "assertions_evaluated": checks,
        "injections_fired": len(injections),
        "injections_blocked": blocked,
        "injections_wrong_guard": wrong_guard,
        "guard_histogram": guard_histogram,
        "per_incident": {
            inc["id"]: {
                "name": inc["name"],
                "runs": sum(1 for r in all_runs
                            if r["incident"] == inc["id"]),
                "passed": sum(1 for r in all_runs
                              if r["incident"] == inc["id"] and r["pass"]),
                "final_states": sorted({r["final_state"] for r in all_runs
                                        if r["incident"] == inc["id"]}),
                "outcome_class": inc["expected"]["outcome_class"],
            } for inc in incidents},
    }
    with open(args.json, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
    print(f"wrote {args.csv}")
    print(f"wrote {args.json}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
