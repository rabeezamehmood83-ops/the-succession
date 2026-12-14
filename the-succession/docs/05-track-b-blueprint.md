# 05 — Track B Blueprint: Formal Methods & Reference Code

**Track B · 2026-11-09 · CC-BY-4.0**

## Purpose

Track B exists to make the project's central claims **breakable**. A
theorem in prose can be admired; a guard that a registered attack cannot
bypass, and a spec whose false claim TLC can falsify on demand, are a
different kind of object — and when any tool *does* break them, the
counterexample becomes a new gray area. The loop is the deliverable:

```
registry/gray_areas.json (GA-xx) ──informs──▶ guards + TLA+ specs
        ▲ │
        └────── counterexamples / EXPLOITED ◀──────────┘
                    succession/attacks.py (scorecard)
```

## The reference implementation (`succession/`)

A zero-dependency, stdlib-only Python package (NFR-1), covered by the
44-test suite (`tests/`):

| Module | Role | Pillar / register |
|---|---|---|
| `errors.py` | every guard failure carries its GA id (FR-12) | — |
| `keys.py` | Principals (HUMAN / AI_SYSTEM / INSTITUTION), canonical signing | — |
| `primitives/` | Ed25519 reference (RFC 8032 vector-checked) + Shamir sharing | FR-3, NFR-6 |
| `log.py` | hash-chained, tamper-evident succession log | FR-13, GA-08/20 |
| `registry.py` | the register as protocol state; digest pinned at arming | GA-20 |
| `liveness.py` | signed heartbeats + `derive_life_status()` that always raises | GA-13 |
| `life.py` | RulingOracle: registered courts, panel rule | Pillar II |
| `judicial.py` | StandingRegistry, AdversarialCourt, EmergencyVeto | Pillars I/III/IV |
| `quorum.py` | Guardian/Quorum: thresholds, rotation bounds, schism alarms | GA-02/06/07/08 |
| `succession.py` | the handover engine (SEALED→…→EFFECTED, FR-1) | — |
| `attacks.py` | 22 registered attacks + scorecard (FR-18) | — |
| `demo.py` | the runnable walkthrough (CI executes it) | — |

The engine's law, mechanically enforced: **effect() consumes rulings,
never signals** — passing a liveness signal raises `LifeGapError`
(GA-13), and a lawful ruling from a registered court must exist.

## The TLA+ modules (`specs/`)

| Module | Claim | Status |
|---|---|---|
| `Succession.tla` (+`MC.cfg`) | the transition machine: `NoSilentCoup` (machine root only after a ruling event), `ProvisionalBounded` (emergency sunsets), `RulingNeedsQuorum`, `WindowDiscipline`, liveness `ProvResolves` | aligned + linted; TLC run pending (free) |
| `LivenessGap.tla` (+cfg) | Theorem 1 as a falsifiable claim: `SilenceImpliesDeath` is stated and refutable by construction — a two-step trace reaches keys-silent-while-legally-alive; `RulingAnchorsLife` holds because legal status is independent of liveness | the executable refutation of "signals substitute for rulings" |
| `Quorum.tla` (+cfg) | `CaptureImpossible`: no sequence of bounded rotations authorizes a handover without a threshold of the CURRENT quorum's signatures | invariant by construction |

`scripts/spec_lint.py` keeps every module/config pair aligned without
Java; running TLC itself (free download) is the Phase 1 milestone.

## Model-checking plan (all free)

1. **Now.** TLC on the three committed configs; archive logs in-repo.
2. ** — adversarial judges.** Split attestation into honest/dishonest
   judge sets; find the dishonest-majority threshold that breaks the
   panel rule → becomes M-12's formal justification.
3. ** — evidence poisoning (GA-21).** Add a forged-attestation
   action with detection probability; measure how the two-source rule
   converts forgery from silent success into a priced attack.
4. ** — schism (GA-08).** Model two courts with conflicting
   rulings; check that M-08's single-log discipline yields at most one
   executed succession.
5. ** — scale.** Increase guardians and horizons; record state-space
   growth; derive the practical bounds within which TLC remains
   decisive.

## Contracts (`contracts/`, testnet-only)

Four Solidity sources mirror the pillars (StandingRegistry,
LifeRulingOracle, SuccessionRegistry, EmergencyVeto). Pillar III is
deliberately not a contract. Status: research/testnet-only, unaudited,
not compiled in CI — see `contracts/README.md`.

## Deliverable discipline

Every Track B artifact states its model bounds and known simplifications
(see `specs/README.md`). Unstated bounds are treated as register
violations: the spec must know what it does not model. The scorecard is
the honesty device: `EXPLOITED` must always be zero, and every outcome
must match the register's claim (FR-18) — a mismatch fails CI.
