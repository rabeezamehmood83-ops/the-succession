# Track B — Formal Specifications (TLA+)

five modules, all TLC-checked — see [`RESULTS.md`](RESULTS.md)

## The modules

| Module | Role | Status under TLC |
|---|---|---|
| `LivenessGap.tla` | The theorem, demonstrated negatively: models the naive signal-based protocol; TLC finds the dead hand (`SilenceImpliesDeath` violated **by construction**) | intended violation — the finding |
| `Succession.tla` | The full judicial cycle: stable → ruling → challenge window → executed, plus provisional seizure with sunset (`drift` bound) and revival. Invariants: `NoSilentCoup`, `ProvisionalBounded`, M-05/M-06 type invariants | **checked clean** |
| `Quorum.tla` | Quorum formation machinery in isolation | **checked clean** |
| `succession.tla` | Register-aligned draft of the same theory from the specification track: signal layer / ruling layer separation, emergency-as-loan with mandatory review | **checked clean** (default + 3-judge models) |
| `SuccessionGate.tla` | verification layer: the Liveness/Life Gap as a guard-removal experiment — one spec, two configs. `SuccessionGate.cfg` (gate on): `NoDualSovereignty`, `LegalityGate`, `DisputeRespect` (action-level via a `disputeAtAct` history variable) all **hold over 2,464 states**. `SuccessionGate-theorem.cfg` (gate off): dual sovereignty **violated** — the theorem made mechanical by real TLC | guarded clean; theorem demo violates as designed |

All five express one idea at different depths: **a signal never executes; only a ruling
does** (M-11 Ruling-Only Effect). `LivenessGap.tla` shows what happens without it;
the others show the machinery that enforces it.

## Running them (₨0)

Requires Java (any JRE ≥ 8) and `tla2tools.jar` — free, from
<https://github.com/tlaplus/tlaplus/releases>.

```bash
# from the repo root, with tla2tools.jar in the working directory:
java -cp tla2tools.jar tlc2.TLC -config specs/MC.cfg specs/Succession.tla
java -cp tla2tools.jar tlc2.TLC -config specs/LivenessGap.cfg specs/LivenessGap.tla # expect the (intended) violation
java -cp tla2tools.jar tlc2.TLC -config specs/Quorum.cfg specs/Quorum.tla
java -cp tla2tools.jar tlc2.TLC -config specs/succession.cfg specs/succession.tla
java -cp tla2tools.jar tlc2.TLC -config specs/SuccessionGate.cfg specs/SuccessionGate.tla # expect: no error
java -cp tla2tools.jar tlc2.TLC -config specs/SuccessionGate-theorem.cfg specs/SuccessionGate.tla # expect: NoDualSovereignty violated
```

Lexer note (cost an afternoon, recorded here so it costs no one else one): this
tla2tools version mis-lexes lowercase `unchanged <<...>>` inside a `/\` conjunct
list — use uppercase `UNCHANGED <<...>>` in conjunct context. TLA+ identifiers
cannot contain hyphens, so the module is `SuccessionGate` (file matches).

The default models are deliberately small (hundreds to low-thousands of distinct
states, seconds to check). They are *not* a claim of correctness at scale; they are a
claim that the **logic** is consistent in non-trivial instances — and, in the
`LivenessGap` case, that the failure mode is *reachable*, which is the theorem.

## `scripts/spec_lint.py` vs real TLC

`make spec` lint-checks module/config pairing structurally (constants assigned,
variables consistent, definitions balanced) using the Python standard library. It does
**not** parse TLA+ — the parse/precedence bugs recorded in `RESULTS.md` all passed the
linter and were caught only by real TLC runs. Use both: the linter in every commit
(fast, stdlib), TLC on every tagged release (slow, decisive).

## Scaling up deliberately

State space grows combinatorially. To explore deeper:

1. Widen the bench: `Judges = {j1, j2, j3}` (see `succession-3judges.cfg` for the
   register-aligned module's version of this).
2. Add a principal or trustee.
3. Use a state constraint to bound exploration, or simulation mode for long traces:
   `java -cp tla2tools.jar tlc2.TLC -simulate num=100000 -config <cfg> <module>`.

If TLC finds a counterexample: **that is a finding, not a failure.** Triage it — spec
bug or protocol gap — and record protocol gaps as gray-area entries (or evidence for
existing ones) via `CONTRIBUTING.md`.

## What is deliberately *not* modeled (yet)

- Real time beyond the drift-bound tick counter (deadlines, expiry windows) — planned future work.
- Multiple competing registers (the Schism Scenario, GA-08) beyond `M-08`'s alarm —
  needs a two-register model.
- Adversarial/dishonest judges (honest-channel assumption in `Succession.tla`).
- Coercion interfaces (hostile institutions, GA-16) — needs an environment-action model.
- Identity continuity across model updates (M-07 Epoch Pinning) — needs a version lattice.

Each "not modeled" item maps to a register entry (GA-xx) or mitigation (F-xx); the mapping is
the point. The specs are the executable subset of the theory, and the register is the
honest ledger of what the executable subset leaves out.
