# REQUIREMENTS

The Succession reference implementation - requirements, with
verification status for each. IDs are stable; new requirements append.

## Functional requirements

| ID | Requirement | Verified by |
|----|-------------|-------------|
| FR-1 | A principal-to-successor handover is modeled as an explicit state machine (SEALED, ARMED, DISPUTED, CEREMONY, EFFECTED, REVERTED, DECLINED). | `tests/test_succession.py::TestLawfulPath` |
| FR-2 | Arming requires a guardian quorum threshold over the published succession notice. | `tests/test_quorum.py::test_threshold_enforced` |
| FR-3 | The epoch succession key is generated fresh per epoch, committed at arming, and reconstructed only from a threshold of Shamir shares at ceremony. | `tests/test_primitives.py::TestShamir`, demo chapter III |
| FR-4 | Effect requires a lawful life ruling (INCAPACITATED or DECEASED) from a registered court; voluntary retirement uses a warrant-backed RETIRED status. | `tests/test_liveness_gap.py`, `tests/test_succession.py` |
| FR-5 | Liveness signals are observable and verifiable, but there is NO function deriving life-status from them; the attempt raises `LifeGapError` (Theorem 1 as code). | `tests/test_liveness_gap.py::TestTheorem1` |
| FR-6 | Challenges require registered standing (Pillar I), a positive bond, and at least two independent evidence sources; they are filed in one pinned venue. | `tests/test_succession.py::test_challenge_without_standing` |
| FR-7 | Conflicting or reversing life rulings require a panel of at least three judges (GA-14). | `tests/test_gray_areas.py` via GA-14 attack |
| FR-8 | Emergency powers carry a mandatory expiry at invocation, a maximum horizon, self-voiding on sunset, and suspension of ordinary effect while active. | `tests/test_succession.py::test_emergency_veto_suspends_effect` |
| FR-9 | An emergency seizure left unreviewed past sunset auto-reverts the epoch (GA-09). | GA-09 attack, demo chapter IV |
| FR-10 | Quorum rotation is bounded per epoch (GA-06) with a jurisdiction diversity floor (GA-02) and duplicate-seat rejection (GA-08). | `tests/test_quorum.py` |
| FR-11 | The gray-area register is loaded from data, self-checked (IDs contiguous, statuses valid), pinned by digest at arming, and mutation after arming blocks effect (GA-20). | `tests/test_gray_areas.py::TestRegisterIntegrity` |
| FR-12 | Every guard failure carries the gray-area ID it defends. | enforced across `succession/errors.py` and engine |
| FR-13 | All protocol events append to a hash-chained log whose verification detects any rewrite. | `tests/test_quorum.py::TestSuccessionLog` |
| FR-14 | Human-authorization statutes are honored per jurisdiction: a signed human warrant with finite validity, correct scope, and matching epoch (GA-03, GA-12). | `tests/test_succession.py::test_nonhuman_officer_rejected`, `::test_expired_warrant_rejected` |
| FR-15 | Registered third-party reliance blocks bare rollback; revert requires a compensation ruling (GA-22). | GA-22 attack |
| FR-16 | Re-anchoring after institutional collapse requires a surviving pillar plus a fully verified log (GA-19). | GA-19 attack |
| FR-17 | The engine refuses to consume self-validating verifier chains (GA-11, open problem OP-1). | GA-11 attack |
| FR-18 | The adversary runs the protocol against all 22 registered attacks; none may be EXPLOITED; attack outcomes must match register claims. | `tests/test_gray_areas.py::TestScorecard` |

## Non-functional requirements

| ID | Requirement | Status |
|----|-------------|--------|
| NFR-1 | Zero runtime dependencies - stdlib Python only, runnable on any machine with Python >= 3.9. | met |
| NFR-2 | Zero-budget reproducibility: tests, demo, model checking, and contract builds all run with free tooling (unittest, TLC, Foundry/Remix, testnets). | met |
| NFR-3 | Deterministic tests: the protocol clock is a logical tick, never wall-clock. | met |
| NFR-4 | Honesty by construction: unsolved problems are labeled OPEN in data, code, and docs - never hidden. | met |
| NFR-5 | The register is a single source of truth; documentation about it is generated (`tools/gen_register_doc.py`). | met |
| NFR-6 | The reference Ed25519 is correct against RFC 8032 vectors but explicitly NOT production-grade (not constant-time); this must stay stated in the module docstring. | met |
| NFR-7 | CI runs the test suite and the demo on push (GitHub Actions, free tier). | met |

## Explicit non-requirements

- No network protocol implementation (p2p transport is out of scope).
- No production deployment path for contracts (testnet only, unaudited).
- No resolution of open problems OP-1..3 - they are research questions and
  are tracked as such.
- No real-world legal instrument templates (warrant/ruling JSON here are
  simulation fixtures, not filings).
