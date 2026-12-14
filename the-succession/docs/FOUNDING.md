# The Succession — Founding Document

*2026-11-10 · status: founding thesis of the protocol*

---

## 1. The problem nobody designed for

Every civilization runs on a **trust root**: the entity whose signature
settles disputes, authorizes money, and binds institutions. For all of
recorded history that root was human — a king, a parliament, a central bank,
a notary. We are now building systems (databases, markets, and increasingly
autonomous intelligences) whose day-to-day operation no longer requires a
human root, while our legal systems still require one for the hardest
moments: death, incapacity, succession, and dissolution.

Nobody has designed the **handover**. What happens to the legal standing of
a trust root when its human holder dies? What happens to a machine
intelligence's authority when the humans who chartered it are gone? Today
the answer is accidental: keys are lost (QuadrigaCX), code freezes
(Parity), courts litigate for a century (Jennens v Jennens, 1798–1915), or
social consensus forks reality in two (The DAO, 2016).

The Succession is the first protocol whose explicit purpose is to make that
handover **lawful and secure at the same time** — and it begins by proving
why the problem is genuinely hard.

## 2. The Verification Gap: three open problems

**Problem 1 — Verification asymmetry.** A machine can *prove* facts about
keys (possession, quorum, liveness) instantly and globally. A court can
*establish* facts about persons (death, incapacity, intent) only slowly and
locally. No existing system lets a fast proof and a slow adjudication
compose without one impersonating the other.

**Problem 2 — Sovereign rollback semantics.** States reverse decisions;
blockchains pre-commit to irreversibility. A succession protocol that
permits reversal can be coerced; one that forbids it entrenches errors —
including the ultimate error, declaring a living hermit dead (the John
Darwin case: "dead" five years, then walked into a police station). The
semantics must be *pre-committed per charter*, not improvised per crisis.

**Problem 3 — Legitimacy under asymmetry.** When the interested parties
have wildly unequal power (a state, a foundation, an AI system, a missing
heir), procedure alone cannot guarantee legitimacy. The protocol can
constrain *who may do what, in which order, with what evidence* — it cannot
manufacture consent. The gray-area register exists to keep this boundary
visible.

## 3. The Liveness/Life Gap theorem

**Statement.** In any succession protocol where (a) the operative trust root
is held under threshold cryptography and (b) the transfer of that root is
recognized by a legal system, there exists no single event that is both a
sufficient cryptographic condition and a sufficient legal condition for
succession. Liveness — the proof that a principal still *operates* — is
closed under cryptography. Life — the fact that a principal is *legally
extant* — is closed under legal procedure. Succession is legitimate only in
the intersection.

**Proof sketch.**
1. *Cryptographic events cannot entail legal death.* A signature (or its
   absence) is evidence, not judgment. Courts accept and override
   cryptographic facts (a forged will may be admitted; a genuine silence may
   be excused); therefore no crypto event logically entails the legal fact
   of death. Hence crypto-only succession is illegitimate in every
   jurisdiction that reviews it.
2. *Legal events cannot entail cryptographic possession.* A ruling that the
   principal is deceased creates entitlement, not key material. If a court
   order could conjure possession, the root would be extractable by
   coercion of the court — destroying the custody guarantee. Hence
   legal-only succession is insecure.
3. *Therefore the transition set is the conjunction*: reconstruction
   ceremony (crypto) ∧ final adjudication (legal) ∧ due process between
   them (challenge window). QED (constructive: the protocol implements
   exactly this conjunction, and INV1 is tested after every protocol step —
   1,440 evaluations in the current run).

**Corollary 1 (the dead-man's-switch tiering).** Because silence is a
crypto fact and death a legal fact, silence must map to *escalating
suspicion*, never to judgment (F10/F14). The top tier opens the courtroom
door; it does not rule.

**Corollary 2 (emergency clause paradox).** An emergency power that can
*decide* collapses the gap and becomes the fastest attack. Emergency may
only *freeze* (F04): it buys time for the conjunction, never substitutes
for it.

**Corollary 3 (the 50-year reading).** As machine intelligences become
operationally persistent, the asymmetric case becomes the general case: an
AI successor can prove possession forever, but its *standing to inherit* is
a legal fact no signature can mint (register entry G11). A civilization
that does not build lawful succession for its trust roots does not get to
keep them.

## 4. Design principles

1. **Two channels, one gate.** Crypto proves *capability*; law establishes
   *authority*; the ceremony is the only door between them (INV5, INV1).
2. **The charter pre-commits.** Irreversibility, forum, thresholds,
   emergency TTLs — decided at creation, not during a crisis (F01, F03,
   F04, F08, G05).
3. **Canonical registry or nothing.** All rulings live in one hash-linked,
   public, append-only registry; two conflicting canons is the disease The
   DAO fork demonstrated (F05, F13, INV6, INV10).
4. **Economics discipline procedure.** Bonds, sanctions and expiry keep
   harassment litigation and freeze-forever attacks unprofitable (F12).
5. **Self-reference containment.** The protocol's own succession (charter
   migration) runs through the protocol's own court and no other (F15).

## 5. What this repository is

It is the first executable artifact of the thesis: a reference
implementation of the two-channel state machine, an executable register of
the 22 gray areas where naive designs break, a TLA+ model of the core
invariants, and a test engine that replays all of them — 528 executions,
1,440 invariant checks, parameterized by documented real-world failures —
with zero budget. It is a foundation to be audited, attacked, and argued
with, not a product.

*Liveness is cryptographic. Life is legal. The succession is the protocol
that keeps them honest with each other.*
