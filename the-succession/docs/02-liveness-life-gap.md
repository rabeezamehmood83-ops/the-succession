# 02 — The Liveness/Life Gap Theorem

**Track A · 2026-11-09 · CC-BY-4.0**
**Claim status: novel to the best of our knowledge; to be submitted as a
workshop paper. If prior art exists, it must be cited and this document
rewritten — see CONTRIBUTING.md.**

## The theorem, informally

> **Liveness is cryptographic. Life is legal.**

"Alive," "competent," "restored" — the predicates that gate every
succession — are judicial determinations, not observable events. A
protocol that triggers an irrevocable transfer of the trust root on a
*cryptographic predicate over signals* (a heartbeat that stops, a
deadline that passes, a quorum of attestations) has substituted a signal
for a ruling. The theorem states that this substitution fails in a
predictable, two-sided way.

## Formal statement

Let **P** be a succession protocol whose irrevocable transfer trigger is
a predicate **T** computable over cryptographically observable signals.
Let **J** be any jurisdiction whose law makes death, incapacity, or
restoration a judicial determination (every known jurisdiction does).
Then at least one of the following holds:

- **(a) UNSAFE.** There exists a world-state in which **T** fires while
  **J** holds that no succession is warranted — a *wrongful execution*.
- **(b) UNSOUND.** There exists a world-state in which **J** holds that
  succession is warranted while **T** cannot fire — a *wrongful
  continuation*.

*Proof sketch.* Judicial determinations depend on facts that are not
cryptographically observable — intent, medical nuance, coercion, context
— and on norms that differ across jurisdictions. Hence for any
computable **T** the set of world-states where **T** and **J** disagree
is non-empty. A disagreement in one direction instantiates (a); in the
other, (b). Since **P** fires exactly when **T** fires, at least one
failure mode is reachable. ∎

The theorem is deliberately conservative: it does not require **T** to
be adversarially attacked, only that law and signal disagree *somewhere*,
which their constitutive difference guarantees.

## Corollaries

- **C1 (The undead hand).** Because **T** must misfire somewhere, an
  adversary can steer world-states into the disagreement region:
  a departed principal's automation keeps signing (*undead keys*,
  GA-13), and instructions drafted long ago keep binding (*dead-hand
  overreach*, GA-12). Silence and activity are equally untrustworthy.
- **C2 (Reversion is priced, not free).** Any regime that can undo an
  executed succession collides with third parties who relied on it;
  rollback therefore needs a reliance ledger and a compensation ruling,
  not an undo button (GA-22, M-15).
- **C3 (The correct shape).** The only architecture compatible with all
  **J** simultaneously is: **signals → ruling → execution**. Signals
  inform; a court ruling decides; execution binds to the ruling, never
  to the signals directly (M-11, Pillar II).

## Empirical anchors

The Gap is not speculative; it is the already-documented friction
between probate law and programmable assets:

- Probate and incapacity determinations take months to years; chain
  finality takes minutes to hours. The two clocks cannot be unified by
  making either faster.
- Courts have long disfavored "dead-hand" control for exactly the
  reasons in C1; smart-contract wills reinstantiate the dead hand and
  collide with the same doctrine (GA-12).
- Personal-scale case studies — a locked phone estate, a recovering
  founder, a two-country corpse — are worked through in
  [03-failure-scenarios.md](03-failure-scenarios.md). If the Gap bites a
  household, it bites a civilization.

## Falsifiable predictions

The theorem earns its keep by being wrong in an observable way if it is
wrong:

1. **P1.** Any deployed auto-succession mechanism (signal-triggered
   transfer of consequential authority) will produce a documented
   wrongful-execution or wrongful-continuation case within its first
   decade.
2. **P2.** No jurisdiction will grant full legal recognition to
   pure-signal succession without an embedded challenge window or
   judicial confirmation requirement.
3. **P3.** "Revival collision" litigation — successor vs. restored
   principal — appears within ten years of any widely adopted digital
   succession scheme.

Kill conditions for the whole project are stated in the top-level
[README](../README.md).

## What Track B does with the theorem

The theorem is enforced three ways at once, all runnable today:

- **As code** (`succession/liveness.py`): `derive_life_status()` accepts
  any liveness record — even a perfect one — and raises `LifeGapError`,
  always. The engine's `effect()` refuses liveness signals by type
  (GA-13).
- **As a falsifiable spec** (`specs/LivenessGap.tla`): the naive claim
  `SilenceImpliesDeath` is stated and TLC-falsifiable by construction —
  a two-step trace reaches keys-silent-while-legally-alive. The
  designed protocol's claim (`RulingAnchorsLife`) holds because legal
  status is modeled as independent of liveness.
- **As an attack** (`succession/attacks.py::GA-13`): the undead-keys
  attack presents signals to `effect()` and to the deriver; both refuse.
  The scorecard outcome must match the register's BLOCKED claim.

Counterexamples, if any tool ever produces one, become register entries.
