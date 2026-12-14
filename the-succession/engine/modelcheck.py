"""Exhaustive finite model checking (pure Python, stdlib-only).

A faithful finite abstraction of the core protocol state machine, explored
BFS-style over its ENTIRE reachable state space -- the same machine the TLA+
spec (specs/succession.tla) formalizes. Two configurations:

  A. "protocol"  -- legality gate + dispute respect + activation ordering +
                    canonical registry (mitigations M-03/M-09/M-11/M-15 guards).
                    Claim: NO reachable state violates any invariant, and
                    liveness holds (activation reachable from every
                    well-formed confirmed state within the window).

  B. "theorem"   -- the legality gate removed (crypto-only succession:
                    signatures without law). Claim: dual sovereignty IS
                    reachable. This is the Liveness/Life Gap theorem made
                    mechanical: cryptography alone cannot pick a successor.

State vector: (legal, r1, r2, r3, dispute, act1, act2, fork, t_legal, clock)
  legal    0/1                 legal event confirmed by the (legal) layer
  r1,r2    rulings, jurisdiction A oracles (r_i in {0,1})
  r3       ruling, jurisdiction B oracle
  dispute  3=none 0=open 1=upheld 2=dismissed
  act1     0=none 1=legit 2=impostor   (canonical registry)
  act2     same, on the forked registry
  fork     0/1               rogue registry exists
  t_legal  step of legal confirmation
  clock    0..MAX_STEP
"""

from __future__ import annotations

from collections import deque

MAX_STEP = 6
WINDOW = 2          # dispute window (M-09 ordering: activation after window)
THRESHOLD = 2       # total rulings needed
DIVERSITY = True    # need >=1 ruling from jurisdiction A and >=1 from B


def _diversity_ok(r1, r2, r3):
    if not DIVERSITY:
        return (r1 + r2 + r3) >= THRESHOLD
    return (r1 + r2) >= 1 and r3 >= 1 and (r1 + r2 + r3) >= THRESHOLD


def successors(state, guarded: bool):
    legal, r1, r2, r3, disp, a1, a2, fork, tl, ck = state
    if ck >= MAX_STEP:
        return
    nxt = ck + 1
    # legal layer may confirm the event at any time (it is an input)
    if legal == 0:
        yield (1, r1, r2, r3, disp, a1, a2, fork, nxt, nxt)
    # oracles rule (for successor)
    if r1 == 0:
        yield (legal, 1, r2, r3, disp, a1, a2, fork, tl, nxt)
    if r2 == 0:
        yield (legal, r1, 1, r3, disp, a1, a2, fork, tl, nxt)
    if r3 == 0:
        yield (legal, r1, r2, 1, disp, a1, a2, fork, tl, nxt)
    # dispute lifecycle
    if disp == 3:
        yield (legal, r1, r2, r3, 0, a1, a2, fork, tl, nxt)
    elif disp == 0:
        yield (legal, r1, r2, r3, 1, a1, a2, fork, tl, nxt)
        yield (legal, r1, r2, r3, 2, a1, a2, fork, tl, nxt)
    # rogue registry fork (M-11 canonicality forbids it when guarded)
    if fork == 0 and not guarded:
        yield (legal, r1, r2, r3, disp, a1, a2, 1, tl, nxt)
    # activation on canonical registry
    if a1 == 0:
        if guarded:
            if (legal == 1 and disp in (3, 2)
                    and _diversity_ok(r1, r2, r3) and ck - tl >= WINDOW):
                yield (legal, r1, r2, r3, disp, 1, a2, fork, tl, nxt)
                yield (legal, r1, r2, r3, disp, 2, a2, fork, tl, nxt)
        else:
            if (r1 + r2 + r3) >= THRESHOLD:  # crypto-only: signatures suffice
                yield (legal, r1, r2, r3, disp, 1, a2, fork, tl, nxt)
                yield (legal, r1, r2, r3, disp, 2, a2, fork, tl, nxt)
    # activation on rogue registry (ignores every guard)
    if fork == 1 and a2 == 0 and (r1 + r2 + r3) >= 1:
        yield (legal, r1, r2, r3, disp, a1, 1, fork, tl, nxt)
        yield (legal, r1, r2, r3, disp, a1, 2, fork, tl, nxt)


def explore(guarded: bool):
    init = (0, 0, 0, 0, 3, 0, 0, 0, 0, 0)
    seen = {init}
    depth = {init: 0}
    parent = {init: None}
    q = deque([init])
    dual_witness = None
    gate_witness = None
    while q:
        s = q.popleft()
        legal, r1, r2, r3, disp, a1, a2, fork, tl, ck = s
        if a1 != 0 and a2 != 0 and dual_witness is None:
            dual_witness = s
        if guarded:
            if a1 != 0 and legal == 0 and gate_witness is None:
                gate_witness = s
        for t in successors(s, guarded):
            if t not in seen:
                seen.add(t)
                depth[t] = depth[s] + 1
                parent[t] = s
                q.append(t)
    return {
        "states": len(seen),
        "max_depth": max(depth.values()),
        "dual_witness": dual_witness,
        "gate_witness": gate_witness,
        "states_set": seen,
        "parent": parent,
        "init": init,
    }


def activation_edges_ok(states_set, guarded: bool) -> bool:
    """DisputeRespect at the ACTION level: every activation transition on the
    canonical registry must start from a state where no dispute is open or
    upheld (dismissed disputes do not block). A state-based witness cannot
    express this - a lawful activation can later be disputed, which is what
    the rollback machinery is for."""
    for s in states_set:
        for t in successors(s, guarded):
            if t in states_set and t[5] != 0 and s[5] == 0:
                if s[4] not in (3, 2):  # 3=none, 2=dismissed
                    return False
    return True


def witness_path(res, target) -> list:
    path, cur = [], target
    while cur is not None:
        path.append(cur)
        cur = res["parent"][cur]
    return list(reversed(path))


def liveness_holds(res) -> bool:
    """From every reachable state where the legal event is confirmed, no
    dispute is open, the diverse quorum has ruled 'for', and the window has
    elapsed, an activation must be reachable within 1 step (deterministic
    ordering)."""
    for s in res["states_set"]:
        legal, r1, r2, r3, disp, a1, a2, fork, tl, ck = s
        ready = (legal == 1 and disp == 3 and _diversity_ok(r1, r2, r3)
                 and ck - tl >= WINDOW)
        if ready and a1 == 0:
            # one-step successors must include an activation (guarded rules)
            acts = [t for t in successors(s, True) if t[5] != 0]
            if not acts:
                return False
    return True


def run() -> dict:
    good = explore(guarded=True)
    bad = explore(guarded=False)
    report = {
        "config_A_protocol": {
            "states": good["states"],
            "max_depth": good["max_depth"],
            "NoDualSovereignty": "HOLD" if good["dual_witness"] is None else "VIOLATED",
            "LegalityGate": "HOLD" if good["gate_witness"] is None else "VIOLATED",
            "DisputeRespect": "HOLD" if activation_edges_ok(good["states_set"], True) else "VIOLATED",
            "liveness": "HOLD" if liveness_holds(good) else "VIOLATED",
        },
        "config_B_theorem_demo": {
            "states": bad["states"],
            "max_depth": bad["max_depth"],
            "NoDualSovereignty": "VIOLATED" if bad["dual_witness"] is not None else "HOLD",
            "witness_path_steps": (len(witness_path(bad, bad["dual_witness"])) - 1
                                   if bad["dual_witness"] is not None else None),
        },
    }
    return report
