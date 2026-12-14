# The Succession

A formal-methods study of the gap between cryptographic liveness and legal
life-status, with a TLA+ model and a reference implementation.

> **myproxy** (see my GitHub profile) is the lead project. This repository is a range piece: it exists to show formal-methods
> rigor, not to be a product.

## Start here

**[paper/liveness-life-gap.md](paper/liveness-life-gap.md)** — a short
position note: the Liveness/Life Gap impossibility-style argument (liveness
is cryptographic; life is legal), the two dual failure modes (the dead hand /
the immortal hand), an explicit answer to the "isn't this just the oracle
problem?" question, and a concrete critique of deployed dead-man switches
and smart-contract wills (Google IAM, Sarcophagus, Parity as an explicitly
labeled analogy, QuadrigaCX, Apple Digital Legacy).

Thesis, in one line: **liveness is cryptographic, life is legal.** Keys prove
a principal is *operating*; only a court can declare a principal *dead,
incapacitated, or restored*. Any protocol that derives life-status from a
liveness signal fails in a predictable, two-sided way — and no code path in
this repository synthesizes life-status from a signal.

## What is here

| Piece | Where | What it is |
|---|---|---|
| Position note | `paper/` | the publishable idea (blog post / workshop short paper) |
| TLA+ model | `specs/` | 6 modules + configs, TLC-checked, outputs archived in `results/tlc/` |
| Dual model checker | `engine/modelcheck.py` | an independent Python finite model-checker that re-derives the same verdicts from scratch |
| Reference implementation | `succession/` | state machine, threshold custody, ruling oracle, heartbeat, registry |
| Test corpus | `register/`, `research/` | 22 gray-area open problems + 25 documented real incidents driving the test matrix |
| Illustrative contracts | `contracts/` | 4 Solidity sketches (registry, oracle, standing, veto) — not audited |
| Threshold custody        | `succession/custody.py`              | Shamir k-of-n custody with commitments — see below |

## Verification (the part to look at)

Three independent verification layers, all runnable with one command
(`python3 run_tests.py`), all green as of the latest run:

**Machine-checked witnesses.** `specs/LivenessGap.tla` states the naive protocol's
claim `SilenceImpliesDeath`; TLC *finds the dead hand* — a witness trace where
keys go silent while the principal is legally alive. The trace is kept as
evidence, not repaired. `specs/SuccessionGate.tla` (guarded: transfers bind to a
ruling) checks clean over its full 2,464-state space; delete the gate and TLC
reaches a `NoDualSovereignty` violation. Both TLC outputs are archived.

**Dual-model-checker cross-verification.** A separate Python finite
model-checker (`engine/modelcheck.py`) re-verifies the same protocol
independently: config A (guarded protocol) — 184 states, all properties hold;
config B (theorem demo) — 964 states, dual-control violated with a 5-step
witness. Two checkers, two languages, same verdict.

| TLC config | States | Result |
|---|---|---|
| `SuccessionGate.cfg` (guarded) | 2,464 | all invariants hold |
| `SuccessionGate-theorem.cfg` (gate removed) | — | `NoDualSovereignty` violated, by design |
| `LivenessGap.cfg` | — | `SilenceImpliesDeath` violated, by design (the theorem) |
| `Succession.tla` + `MC.cfg` | 825 | `NoSilentCoup`, `ProvisionalBounded` hold |
| `Quorum.cfg` | 18,015 | quorum machinery consistent |
| `succession.cfg` | 5,465 | no unratified transfer; emergency powers expire |
| `succession-3judges.cfg` | 23,273 | same, larger disagreeing bench |
| `SuccessionCore.cfg` | 580 distinct | clean |

**Scenario campaigns.** 554/554 fault-injection matrix runs (22 gray areas ×
mitigation stacks × 6 seeds) with 8 real-case replays · 500/500 real-data campaign
runs (25 documented incidents × 20 seeds, 8,069 assertions, 809 adversarial
injections blocked) · 1,488/1,488 family cross-verification instances ·
82/82 integrity tests.

```bash
make test # unit suite
make realdata # the 500-run real-data campaign
make families # 1,488 cross-verification instances
make check # register consistency + coverage matrix + TLA+ lint
make demo # protocol walkthrough; every attack must end BLOCKED
python3 run_tests.py # full verification (one command)
```

Requires Python 3.10+ (`cryptography` for the reference implementation's
signatures). Deterministic and seeded; the only inputs are the register and
the corpus. TLC itself needs Java + the free `tla2tools.jar` (see
`specs/RESULTS.md`); archived TLC outputs are committed.

## Threshold custody

The one field-relevant, reusable component lives in `succession/custody.py`:
Shamir k-of-n secret sharing over the secp256k1 field
prime, per-share hash commitments, fingerprint backstop, generation-monotone
resharding, and a small CLI. Reference-quality, honestly scoped, not audited.

## The rest is backdrop

The gray-area register (22 open problems, e.g. state capture of oracles,
rollback pricing, verifier regress), the on-chain judiciary design
(`docs/verification-layer/`), and the governance documents are the
conceptual backdrop that motivated the theorem and the test corpus. They are
kept, complete, but they are not the point — the note in `paper/` is.

## Honest scope

- Reference implementation: validates protocol semantics. Not audited, not
  production, not consensus-integrated.
- "Real data" = parameterizations and narratives from documented public
  cases (`research/real_incidents.json`, `register/real_cases.json`). No live
  system ran these tests; no figure here is a legal finding.
- The hardest register entries stay open by design; the register records
  limits instead of pretending the code solves them.

## License

Code MIT; documents CC-BY-4.0. See `LICENSE` (code) / `LICENSE-DOCS.md` (documents).
