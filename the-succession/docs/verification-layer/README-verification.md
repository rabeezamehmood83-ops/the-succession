# The Succession

**The world's first cryptographic succession protocol: the lawful, secure
transfer of a civilizational trust root from a human (or human institution)
to a successor -- human or machine.**

November 2026 · License: MIT · Budget: ₨0 (free toolchains,
public data only)

> **The Liveness/Life Gap Theorem.** *Liveness is cryptographic; life is
> legal.* A protocol can bound everything about its reaction to a trust
> root's termination, but the determination of death itself belongs to
> courts, not to cryptography. The Succession is designed around that
> boundary instead of pretending it does not exist.

## What was just verified (all green, reproducible)

| Verification layer | Result |
| --- | --- |
| Scenario matrix (22 gray areas × variants × 6 seeds) | **522/522 pass** |
| Real-case replays (8 documented public cases) | **32/32 pass** — model reproduces every historical outcome class |
| Exhaustive finite model check — guarded protocol | **184 states, all invariants HOLD** (no dual sovereignty, legality gate, dispute respect, liveness) |
| Exhaustive model check — theorem demo (legality gate removed) | dual sovereignty **reachable in 5 steps** — the theorem made mechanical |
| Integrity/unit tests | **82/82 pass** |
| **Total** | **638 verification tests, 0 failures** (≈8 s, stdlib-only, seeded) |

Full detail: [`report/test-report.md`](report/test-report.md) (regenerate:
`python3 run_tests.py`).

## The repository

```
the-succession/
├── README.md <- you are here
├── LICENSE MIT
├── SECURITY.md disclosure policy (design/model channels)
├── roadmap.md Track A (theory) + Track B (practice), ₨0
├── run_tests.py ONE command: full verification run
├── docs/
│ ├── FOUNDING.md thesis, theorem, design principles
│ ├── VERIFICATION-GAP.md the three open problems
│ ├── THREAT-MODEL.md adversary classes, defenses, honest residuals
│ ├── ONCHAIN-JUDICIARY.md 4 pillars, 15 mitigations, dispute lifecycle
│ ├── KEY-CUSTODY.md ceremony, shards, duress keys, dead-man
│ ├── COMPLIANCE.md succession/tax/sanctions/privacy checklist
│ │ (incl. Pakistan/Muslim-personal-law hooks)
│ ├── GOVERNANCE.md upgrades, evidence gate, re-genesis covenant
│ └── GLOSSARY.md
├── register/
│ ├── gray-area-register.json 22 gray areas: parameters, adversaries,
│ │ expected violations, linked real cases
│ ├── mitigations.json 15 mitigations in 4 pillars, with neutralizes maps
│ └── real-cases.json The DAO, Parity, QuadrigaCX, Mt. Gox,
│ Kleiman v. Wright, Tornado Cash,
│ Satoshi dormancy, Howells -- with sources
├── specs/
│ ├── succession.tla TLA+ core state machine (legality gate,
│ │ dispute lifecycle, ordering, rogue registry)
│ ├── succession.cfg TLC config: guarded protocol (invariants HOLD)
│ └── succession-theorem.cfg TLC config: gate removed (dual sovereignty
│ reachable) -- run with tla2tools if you have Java
├── engine/ fault-injection harness + model checker
│ ├── model.py invariants, severities, mitigation stack
│ ├── pathogens.py 16 failure-class injectors
│ ├── scenario.py real-case calibration + axis sampling
│ ├── matrix.py the 522-run grid + 32 replays
│ ├── modelcheck.py exhaustive BFS model checker (stdlib)
│ └── report.py generates report/
├── tests/ unittest suite (integrity, determinism,
│ model-check, matrix, replays)
└── report/ generated: test-report.md + test-report.json
```

## Run it

```bash
python3 run_tests.py # full verification: ~8 s, zero dependencies
python3 -m unittest discover tests -t . # just the unit suite
```

Requires only Python ≥ 3.10. No accounts, no keys, no network, no budget.

## The 22 gray areas (the honest core)

Standing · Jurisdiction shopping · Schism · Emergency-clause paradox ·
Dead man's delay · Presumption-of-death discrepancy · Incapacity twilight ·
Coercion window · Oracle collusion · Oracle capture · Successor preimage
ambiguity · Revocation race · Quorum drift · Registry fork · Inheritance vs
trusteeship · Forced heirship · Spousal elective share · Tax event trigger ·
Sanctions clash · Post-mortem privacy · Time-lock vs court order · Res
judicata escape.

Each is registered with parameters, an adversary, an expected baseline
violation, applicable mitigations, and real-case links. The harness **confirms
every baseline violation occurs without mitigations** (the gray areas are real in
the model) and **shows the full mitigation stack neutralizes 21 of 22** — with the
22nd (GA-10, state capture of the oracle layer) **declared as mitigated-
not-eliminated** rather than pretended away.

## Design in one paragraph

Succession requires composing two proof systems that do not trust each
other. Cryptography verifies keys, commitments, ordering and quorums; law
determines death, capacity, identity and legitimacy. The protocol's
LegalityGate makes each necessary and neither sufficient: no activation
without a diverse legal quorum, no legal event without cryptographic
procedure. Four pillars operationalize this — standing and bonds, rulings
with diversity, delayed finality with on-chain res judicata, and custody
mechanics with duress keys and dead-man triggers — fifteen mitigations total,
each mapped to the gray areas it neutralizes, all formalized in TLA+ and
exhaustively checked in pure Python.

## Honest limitations (also in the report)

1. This validates the **protocol design** (model level), not deployed
   contract code — none exists yet (that is Track B).
2. Vacancy floor with all mitigations equals the lawful determination latency
   (≈30–60 days in the model's granularity). The theorem forbids promising
   less.
3. GA-10 (state capture of oracles) has no complete mitigation; only mitigation.
4. "Real data" = documented public incident parameters used as calibration
   and replay inputs; the model reproduces outcome classes, it does not
   re-litigate facts.

## Where to read next

- Five minutes: `docs/FOUNDING.md` (thesis + theorem), then this README's
  verification table.
- Thirty minutes: `docs/VERIFICATION-GAP.md`, `register/gray-area-register.json`,
  `report/test-report.md`.
- Deep: `docs/ONCHAIN-JUDICIARY.md`, `specs/SuccessionGate.tla`, `engine/`.
