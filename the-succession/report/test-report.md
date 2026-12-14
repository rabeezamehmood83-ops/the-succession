# The Succession -- Verification Report

Generated: 2026-12-14T10:37:47+00:00  |  Version 1.0.0

**Totals: 554 tests, 554 passed, 0 failed.**

Method: fault-injection simulation over the registered gray areas,
parameterized by real public case data (first 3 seed slots per variant)
and axis sampling (remaining slots), plus direct real-case replays and
an exhaustive finite model check. Seeded => fully reproducible.

## Model checking (exhaustive state-space exploration)

- Config A (protocol with mitigations): 184 reachable states, depth 6; NoDualSovereignty=HOLD, LegalityGate=HOLD, DisputeRespect=HOLD, liveness=HOLD
- Config B (legality gate removed -- theorem demo): 964 states; NoDualSovereignty=VIOLATED (witness path of 5 steps)

## Per gray area

| GA | Title | Class | Baseline confirmed | Mitigation runs pass | Full-stack clean | Real-data runs |
|---|---|---|---|---|---|---|
| GA-01 | The Standing Problem | STANDING | 6/6 | 12/12 | 6/6 | 0 |
| GA-02 | Jurisdiction Shopping | FORUM | 6/6 | 12/12 | 6/6 | 3 |
| GA-03 | Schism Scenario | SCHISM | 6/6 | 18/18 | 6/6 | 3 |
| GA-04 | Emergency Clause Paradox | COLLUSION | 6/6 | 12/12 | 6/6 | 0 |
| GA-05 | Dead Man's Delay | VACANCY | 6/6 | 12/12 | 6/6 | 3 |
| GA-06 | Presumption-of-Death Discrepancy | SCHISM | 6/6 | 18/18 | 6/6 | 0 |
| GA-07 | Incapacity Twilight | VACANCY | 6/6 | 12/12 | 6/6 | 0 |
| GA-08 | Coercion Window | COERCION | 6/6 | 12/12 | 6/6 | 0 |
| GA-09 | Oracle Collusion | COLLUSION | 6/6 | 18/18 | 6/6 | 0 |
| GA-10 | Oracle Capture (State Pressure) | COLLUSION | 6/6 | 12/12 | 6/6 | 3 |
| GA-11 | Successor Preimage Ambiguity | IDENTITY | 6/6 | 12/12 | 6/6 | 3 |
| GA-12 | Revocation Race | RACE | 6/6 | 12/12 | 6/6 | 3 |
| GA-13 | Quorum Drift | DRIFT | 6/6 | 12/12 | 6/6 | 3 |
| GA-14 | Registry Fork | FORK | 6/6 | 12/12 | 6/6 | 3 |
| GA-15 | Inheritance vs Trusteeship | HEIRSHIP | 6/6 | 6/6 | 6/6 | 3 |
| GA-16 | Forced Heirship Clash | HEIRSHIP | 6/6 | 6/6 | 6/6 | 0 |
| GA-17 | Spousal Elective Share | HEIRSHIP | 6/6 | 6/6 | 6/6 | 3 |
| GA-18 | Tax Event Trigger | TAX | 6/6 | 6/6 | 6/6 | 0 |
| GA-19 | Sanctions Clash | SANCTIONS | 6/6 | 6/6 | 6/6 | 3 |
| GA-20 | Post-mortem Privacy | PRIVACY | 6/6 | 12/12 | 6/6 | 3 |
| GA-21 | Time-lock vs Court Order | TIMELOCK | 6/6 | 18/18 | 6/6 | 3 |
| GA-22 | Res Judicata Escape | RESJUDICATA | 6/6 | 12/12 | 6/6 | 3 |

## Real-case replays (historical outcome vs model)

| Case | Model outcome (baseline) | Note | Result |
|---|---|---|---|
| the-dao-2016 | schism | model reproduces history | PASS |
| the-dao-2016 | schism | model reproduces history | PASS |
| parity-multisig-2017 | permanent-freeze | model reproduces history | PASS |
| parity-multisig-2017 | permanent-freeze | model reproduces history | PASS |
| quadrigacx-2018-2019 | prolonged-vacancy | model reproduces history | PASS |
| quadrigacx-2018-2019 | prolonged-vacancy | model reproduces history | PASS |
| mtgox-2014 | prolonged-vacancy | model reproduces history | PASS |
| mtgox-2014 | prolonged-vacancy | model reproduces history | PASS |
| kleiman-wright-2018-2024 | identity-contest | model reproduces history | PASS |
| kleiman-wright-2018-2024 | identity-contest | model reproduces history | PASS |
| tornado-cash-2022-2025 | wrongful-activation | model reproduces history | PASS |
| tornado-cash-2022-2025 | wrongful-activation | model reproduces history | PASS |
| satoshi-dormancy | unresolvable-no-legal-event | model reproduces history | PASS |
| satoshi-dormancy | unresolvable-no-legal-event | model reproduces history | PASS |
| howells-2025 | access-loss | model reproduces history | PASS |
| howells-2025 | access-loss | model reproduces history | PASS |

## Mitigation effectiveness

| Mitigation | Runs | Passes | Gray areas covered |
|---|---|---|---|
| M-01 | 18 | 18 | 3 |
| M-02 | 12 | 12 | 2 |
| M-03 | 30 | 30 | 5 |
| M-04 | 6 | 6 | 1 |
| M-05 | 24 | 24 | 4 |
| M-06 | 30 | 30 | 5 |
| M-07 | 12 | 12 | 2 |
| M-08 | 24 | 24 | 4 |
| M-09 | 18 | 18 | 3 |
| M-10 | 6 | 6 | 1 |
| M-11 | 18 | 18 | 3 |
| M-12 | 6 | 6 | 1 |
| M-13 | 18 | 18 | 3 |
| M-14 | 6 | 6 | 1 |
| M-15 | 30 | 30 | 5 |

## Honest limitations

1. Model-level validation: pathogens are semi-scripted injections; this
   validates protocol design against registered failure classes, not
   deployed contract code (none exists).
2. Vacancy floor: with the full mitigation stack, vacancy equals the lawful
   determination latency (1-2 steps = 30-60 days). The Liveness/Life Gap
   theorem forbids promising less: liveness is cryptographic, life is legal.
3. GA-10 (oracle capture) has NO sufficient single mitigation; only the full stack
   mitigates it, and state-level coercion is reduced, not eliminated.
4. 'Real data' = public, documented incident parameters (amounts, delays,
   jurisdictions, outcomes) from the cited cases, used as calibration and
   replay inputs; the model reproduces their outcome classes, it does not
   re-litigate their facts.