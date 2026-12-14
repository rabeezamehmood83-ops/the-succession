# FOUNDING.md -- The Founding Document of The Succession

November 2026

## 1. The Problem

Every civilization runs on trust roots: the institutions whose word is final
when everything else is contested. For five thousand years those roots were
human -- kings, courts, registries, notaries -- and their succession was
governed by law: wills, inheritance, probate, coronation rites.

We are now building the first non-human trust roots. Protocol rule-sets --
blockchain consensus, DAO treasuries, autonomous contracts, and eventually
AI systems that hold and move civilization-scale value -- already decide
more about more people's lives than many courts do. Yet none of them has a
lawful, secure, tested way to change hands.

**The Succession is the world's first cryptographic succession protocol:
the lawful, secure transfer of a civilizational trust root from a human (or
human institution) to a successor -- human or machine -- under dispute
resolution that both cryptography and law can accept.**

It is not a will executed on a blockchain. It is the missing institutional
layer: a protocol that treats succession of the trust root itself as a
first-class, verifiable, dispute-ready operation.

## 2. The Theorem (why this is not an engineering problem)

> **Liveness/Life Gap Theorem.** Liveness is cryptographic; life is legal.
> A succession protocol can bound everything about the *reaction* to a
> trust-root termination event, but it cannot bound -- and must not
> pretend to bound -- the *legal determination* of that event itself.

Proof sketch (informal): cryptographic verification can establish, at any
time t, that a signature is valid, that a quorum attested, and that a key
matches a registry preimage. It cannot establish that the human whose key
is silent is dead, incapacitated, or coerced -- that determination is a
finding of law, produced by courts under jurisdiction-specific standards
(affidavit, hearing, exhumation, years of absence). Therefore:

1. Any protocol that activates succession on cryptographic evidence alone
   is falsifiable by a living root (or an impostor holding a key).
2. Any protocol that waits for legal determination has liveness bounded
   below by the legal layer's latency -- unboundable in cryptographic
   terms.
3. The correct design is therefore a *gate*: cryptography verifies the
   successor and the procedure; law confirms the event; neither suffices
   alone.

The protocol encodes this as the **LegalityGate** invariant. The TLA+
specification (`specs/SuccessionGate-theorem.cfg`) makes it mechanical: remove
the legality gate and dual sovereignty becomes reachable in 5 steps.

## 3. Design Principles

1. **No Dual Sovereignty** -- at any instant there is at most one active
   trust root. Two live roots, even transiently, is the deepest failure
   class (The DAO fork, ETH/ETC, is the canonical precedent).
2. **Legality Gate** -- succession requires (i) a confirmed legal event,
   (ii) a diverse oracle quorum, (iii) dispute-window expiry, (iv) a key
   preimage match. Each is necessary; none is sufficient.
3. **Bounded Vacancy** -- after legal confirmation, activation must be
   possible within a small, mitigated number of steps. The bound is measured
   from legal confirmation, never from death itself.
4. **Dispute Monotonicity & Finality** -- disputes with standing freeze
   activation; resolved disputes receive finality attestations that later
   forums cannot reopen (on-chain res judicata).
5. **Honest residuals** -- some gray areas (notably state capture of the
   oracle layer, GA-10) have no complete mitigation. The protocol declares them
   rather than pretending.

## 4. What exists here

- `register/gray-area-register.json` -- 22 gray areas, each with failure
  class, parameters, adversary, expected baseline violation, and linked
  real cases.
- `register/mitigations.json` -- 15 mitigations in 4 pillars (the on-chain judiciary).
- `register/real-cases.json` -- 8 documented public cases (The DAO, Parity,
  QuadrigaCX, Mt. Gox, Kleiman v. Wright, Tornado Cash, Satoshi dormancy,
  Howells) with calibration values.
- `specs/` -- TLA+ formalization + TLC configs; mirrored by an exhaustive
  pure-Python model checker (`engine/modelcheck.py`).
- `engine/` + `tests/` + `run_tests.py` -- fault-injection verification
  harness; 554 scenario runs on real-case-calibrated data + 82 integrity
  and model-check tests. **All green.**
- `report/` -- generated verification report with per-gray-area results.

## 5. Non-goals

- This is not legal advice and creates no legal instrument.
- This is not deployed contract code; it is a protocol design, formally
  specified and model-verified, ready for Track B implementation.
- The protocol does not prevent fraud by the root during life (QuadrigaCX's
  fraud happened before any succession question arose); it secures the
  transition.

## 6. The Two Tracks

- **Track A (theory)**: the Liveness/Life Gap theorem, the verification-gap
  open problems, TLA+ maturity, publication. See `docs/VERIFICATION-GAP.md`.
- **Track B (practice)**: testnet implementation of the on-chain judiciary,
  oracle-network pilot, custody ceremony pilot. See `roadmap.md`.

Both tracks run at zero budget by construction (free toolchains, public
data, open infrastructure).
