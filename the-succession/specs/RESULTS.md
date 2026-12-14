# TLC Results — Archived Model-Checking Evidence

generated 2026-11-09 · tool: `tla2tools.jar` , OpenJDK 21

**All four modules in `specs/` now run under TLC.** Three check clean; one fails
*by construction* — and that failure is the project's theorem, demonstrated.

| Module | Model config | Result | What it proves |
|---|---|---|---|
| `Succession.tla` | `MC.cfg` | **No error** (825 states, 296 distinct) | `NoSilentCoup` — machine holds the root only after a court has ever ruled; `ProvisionalBounded` — M-08 sunset clock |
| `LivenessGap.tla` | `LivenessGap.cfg` | **`SilenceImpliesDeath` violated — by construction** | the *negative* demonstration: a heartbeat-substitutes-for-ruling protocol dead-hands. The violation IS the Liveness/Life Gap |
| `Quorum.tla` | `Quorum.cfg` | **No error** (18,015 states, 2,272 distinct) | quorum/ruling machinery consistent |
| `succession.tla` (register-aligned draft) | `succession.cfg` | **No error** (5,465 states, 1,248 distinct) | `NoUnratifiedTransfer` (M-11 Ruling-Only Effect), `EmergencyHasPendingCase` (anti-preemption), `RulingsTerminate` (no institutional dead hand), `EmergencyPowersExpire` (M-09) |
| `succession.tla` scaled | `succession-3judges.cfg` | **No error** (23,273 states, 4,000 distinct) | same, with a larger, disagreeing bench (3 judges, quorum 2) |

The `LivenessGap` result deserves emphasis: the module models the naive protocol —
transfer on signal silence — and TLC *finds the dead hand*. We keep the failing
counterexample deliberately. A theorem about failure modes is best evidenced by a
machine-found instance of the failure.

## Reproduce

```bash
java -cp tla2tools.jar tlc2.TLC -config specs/MC.cfg specs/Succession.tla
java -cp tla2tools.jar tlc2.TLC -config specs/LivenessGap.cfg specs/LivenessGap.tla # expect: invariant violated (intended)
java -cp tla2tools.jar tlc2.TLC -config specs/Quorum.cfg specs/Quorum.tla
java -cp tla2tools.jar tlc2.TLC -config specs/succession.cfg specs/succession.tla
java -cp tla2tools.jar tlc2.TLC -config specs/succession-3judges.cfg specs/succession.tla
```

(₨0: `tla2tools.jar` is a free download from
<https://github.com/tlaplus/tlaplus/releases>; it is not committed to the repository.)

## Development history (honest record)

TLC earned its keep six times while closing roadmap item B2. All mitigations are in the
committed modules; each is a lesson the register already predicted.

1. **`Succession.tla` — constants list** (parse error): TLA+ requires comma-separated
   identifiers in `CONSTANTS`/`VARIABLES`; newline-separated lists with interleaved
   comments parse as a single identifier followed by garbage. Mitigated.
2. **`Succession.tla` — `NULL`** (semantic error): not a TLA+ builtin; defined as
   `NULL == "null"`.
3. **`Succession.tla` — `Vars` vs `vars`**: the temporal suffixes `[]_vars`/`WF_vars`
   resolve an operator literally named `vars`. Renamed.
4. **`Succession.tla` — precedence bug in `OpenRuling`** (real counterexample found by
   TLC): `everRuled' = everRuled \/ (r = "incapable")` parses as
   `(everRuled' = everRuled) \/ (r = "incapable")` — so when the ruling *is*
   "incapable", the right disjunct is `TRUE`, `everRuled'` goes unconstrained, and TLC
   correctly reports the action as not specifying the successor state. Mitigated with
   explicit parentheses: `everRuled' = (everRuled \/ (r = "incapable"))`.
5. **`succession.tla` — ordering** (semantic errors): `Init` must be defined before
   `Spec` references it; `vars` must be lowercase (same lesson as 3).
6. **`succession.tla` — unsatisfiable leadsto** (real counterexample): the first draft
   stated `RulingsTerminate` as `pending # {} ~> ∃c ∈ pending : c ∈ rulings`. TLC
   violated it — correctly — because `Rule` removes a candidate from `pending` in the
   very step it enters `rulings`, so a drained queue makes the right side unsatisfiable.
   Reformulated per-candidate: `\A c ∈ Candidate : (c ∈ pending ~> c ∈ rulings)`.

**Lesson, twice over:** the failures were spec bugs, not protocol bugs — and TLC caught
each in seconds. That is what Track B exists for. (Note: `scripts/spec_lint.py` checks
module/config alignment structurally; it does not parse TLA+. Only a real TLC run
catches the above. Keep both tools in the loop.)

## Scope caveat (repeat, because it matters)

These results apply to the finite models above. They establish that the *logic* of the
theorem (in both its positive and negative form), M-08/M-09/M-11, and the quorum
machinery is consistent in non-trivial instances. They do not establish correctness of
any deployment. Deeper models (2 principals, real time, schism, adversarial judges) are
milestone B2-residual / work in `ROADMAP.md`.
