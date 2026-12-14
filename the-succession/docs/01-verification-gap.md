# 01 — The Verification Gap: Three Open Problems

**Track A · 2026-11-09 · CC-BY-4.0**

Classical cryptography rests on a quiet assumption: the verifier is at least
as strong as the prover, or can afford to be for the properties that matter.
Signatures verify in polynomial time; certificates are shorter than proofs.
The Succession concerns the regime where this assumption fails **by
construction**: the entity receiving the trust root is, definitionally, more
computationally capable than any human or human institution that must
legitimize receiving it. We call this the **Verification Gap**, and it
decomposes into three problems that are open, serious, and unsolved on any
30–50 year horizon.

---

## VS-1 — Verification Asymmetry

**Statement.** There exists no known protocol by which a verifier strictly
weaker than the verified can gain durable, high-confidence knowledge of the
verified's consequential properties (competence, alignment, continuity of
identity) without either trusting an intermediary or reducing the claim to
something weak enough to be uninformative.

**Why it is genuinely open.** Interactive proof systems (IP, PCP, zk-SNARKs)
verify *specific computations*, not *character*: they can prove "this model
was produced by this training run" far more easily than "this model should be
sovereign." Replication and benchmarking verify behavior on sampled tasks;
sovereignty decisions are about the unsampled tail, exactly where sampling
evidence is weakest. Economic mechanisms (bounties, audits, markets) convert
verification into incentive problems and inherit their collapse modes.

**Why it matters here.** Every succession ceremony in history required the
heir to be *recognized* by the outgoing order. VS-1 says recognition may be
impossible in principle, not merely hard in practice. The judicial
architecture of [04](04-judicial-architecture.md) is designed to remain
legitimate while recognizing *only what can be recognized* — which is why it
rules on procedure, not on quality.

**Candidate directions.** Procedural verification (verify the *process*, not
the agent); quorum attestation with adversarial diversity (M-06, structural
separation); abstraction audits — verifying claims about a model through
deliberate, lossy summaries whose loss is itself audited; long-horizon
displays of constrained behavior.

**Falsification.** A verifier protocol that demonstrably and durably
characterizes a system more capable than its verifiers, without an
intermediary, would collapse VS-1 and materially change the architecture.

## VS-2 — The Rollback Semantics of Sovereignty

**Statement.** Cryptographic state transitions are final; legal judgments are
appealable and reversible; biological death is irreversible; medical recovery
is common. No framework currently defines *when a trust-root transfer may be
undone, by whom, at what cost, and with what finality semantics across all
three layers simultaneously.*

**Why it is genuinely open.** Finality in blockchains is a consensus
property; finality in law is a doctrine (res judicata) with explicit
exception machinery (fraud, new evidence, jurisdiction); finality in life is
empirical. A succession protocol must compose all three, and naive
composition is either unsafe (fires without warrant — GA-12's revival
collision) or deadlocked (never fires because reversal is always possible).
The Deep-Design problem: reversal capability is itself authority — who holds
the undo key holds the throne.

**Where the register bites.** GA-12 (Dead-Hand Overreach), GA-22
(Reversion Contention), GA-17 (Doctrine Drift), GA-19 (The Orphaned
Epoch), M-09 (Sunset Enforcement), M-15 (Reliance Ledger).

**Candidate directions.** Dual finality: cryptographic finality plus legal
finality on separate clocks, with the challenge window as the interlock;
bounded reversal priced by an explicit cost curve; "sunset finality" — all
emergency transfers auto-revert unless confirmed ([M-09]).

**Falsification.** A worked, formally checked semantics under which a single
reversal operator is simultaneously sound across legal, cryptographic, and
biological layers.

## VS-3 — Legitimacy Under Asymmetry

**Statement.** Every existing theory of political legitimacy assumes the
governed can, at least in principle, understand what they are consenting to.
When the successor's decisions are constitutively incomprehensible to the
governed, consent theory does not merely strain — it does not apply. What, if
anything, makes such a transfer legitimate?

**Why it is genuinely open.** This is not a cryptography problem and not a
law problem; it is a gap where the two disciplines each assume the other
holds the answer. Incomprehensible consent (GA-04) is already doctrine-adjacent
in contract law (unconscionability, adhesion contracts), but no doctrine
scales to "cannot comprehend *at all*," and none has ever been applied to a
change of sovereign.

**Where the register bites.** GA-03 (Human-Authorization Statutes), GA-04
(Incomprehensible Consent), GA-16 (Contested Personhood of the Successor),
GA-17 (Doctrine Drift).

**Candidate directions.** Comprehension proxies — consent to *categories* of
authority rather than contents, with category boundaries adjudicated; fiduciary
models — legitimacy routed through duties of care and loyalty rather than
consent; precedent accumulators — legitimacy as the unbroken, pinned chain of
challengeable rulings (M-07 epoch pinning, M-14 re-anchoring) rather than as a
founding act.

**Falsification.** Any account under which an incomprehensible transfer
acquires legitimacy *without* fiduciary structure or precedent-chain anchoring
would force a rewrite of Pillar IV.

---

## Status

All three problems are open. The register (GA-01..GA-22) is the running list
of their concrete instances; the judicial architecture is the running sketch
of their concrete mitigations; the TLA+ module is where claimed mitigations
get broken. If the Verification Gap dissolves — if VS-1, VS-2, and VS-3 are
all solved — The Succession becomes a historical document. That outcome is
preferred.
