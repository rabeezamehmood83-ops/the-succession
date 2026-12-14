# Roadmap

November 2026 · Budget constraint: ₨0 (free toolchains,
public data, open infrastructure only)

## Track A -- Theory (publication-grade)

| Milestone | Deliverable | Tooling (free) | Status |
| --- | --- | --- | --- |
| A1. Theorem statement + proof sketch | Liveness/Life Gap, in FOUNDING.md §2 | -- | drafted |
| A2. Verification-gap formalization | three open problems, VERIFICATION-GAP.md | -- | drafted |
| A3. TLA+ core machine | specs/SuccessionGate.tla + 2 TLC configs | Java + tla2tools.jar (free) | spec complete; TLC optional (Python checker is authoritative here) |
| A4. Exhaustive finite model check | engine/modelcheck.py, 184+964 states, invariants HOLD / theorem witnessed | stdlib Python | done |
| A5. Gray-area register | 22 areas, 15 mitigations, 8 real cases | -- | done |
| A6. Adversarial review | external critique of register + theorem | public review | open |
| A7. Paper draft | "The Liveness/Life Gap: Legally-Bounded Liveness for Trust-Root Succession" | LaTeX (free) | open |

## Track B -- Practice (implementation)

| Milestone | Deliverable | Dependency | Status |
| --- | --- | --- | --- |
| B0. Model-validated design | this repository (554 scenario runs + 82 tests, all green) | -- | done |
| B1. Custody ceremony prototype | M-08 sharding + duress + dead-man, as a library | stdlib + audited crypto lib (free/open) | open |
| B2. Judiciary state machine | M-01..M-15 as a reference implementation in a sandboxed chain VM | free testnet | open |
| B3. Legal-oracle pilot | attestation relay with staking/slashing (M-05/M-06) | volunteer jurisdictions, free | open |
| B4. Local counsel opinions | COMPLIANCE.md §7 gates | pro-bono / clinical programs | open |
| B5. Testnet succession rehearsal | end-to-end drill with a mock estate | free testnet | open |
| B6. Post-mortem audit protocol | how a real succession is reviewed after the fact | -- | open |

## Sequencing logic

Track A and B0 are complete enough to be reviewed NOW. B1 can start
without any deployment (it is a library with a formal spec). B2/B3 require
the B1 ceremony to exist. B4 runs in parallel from day one because the
reserve sizing (M-13) and forum pre-commitment (M-02) are legal-engineering
parameters, not code.

## The ₨0 discipline (kept throughout)

- Formal verification: TLA+ is free; the authoritative checker in this
  repo is pure stdlib Python.
- Test data: all 8 cases are public, documented incidents; no paid datasets.
- Computation: the full 638-test verification run completes in ~8 seconds
  on a laptop-class CPU.
- Infrastructure: no hosted services; everything runs offline.

## Success criteria

1. All 22 gray areas: baseline confirmed, full stack neutralizes (GA-10:
   mitigated, declared) -- currently true in the model.
2. Model check: all invariants HOLD over the entire reachable space;
   theorem demo reproduces dual sovereignty without the gate -- true.
3. One external adversarial review of the register (A6).
4. One custody-ceremony prototype with formal test vectors (B1).
5. One counsel opinion in one real jurisdiction (B4).
