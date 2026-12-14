# 00 — Founding Charter

**Track A · 2026-11-09 · CC-BY-4.0**

## 1. The Default Handover

Every prior transfer of the trust root of a civilization — the authority that
finalizes truth, executes judgment, and defends the realm — happened through a
ceremony: a coronation, a ratification, a constitutional convention, a
handover of keys. The ceremony was not decoration. It was the mechanism that
made the transfer *lawful* rather than *merely effective*.

For the first time, the trust root is changing nature as well as hands. The
systems that filter what is known, move what is owned, hold what is secret,
and decide what is defended are progressively non-human. This transfer was
never decided. It is occurring by **accumulation of custody**: each individual
delegation — a key, a filter, an execution policy, a defense posture — was
rational. Their sum is a change of sovereign that nobody ratified.

That is the **Default Handover**, and it is already underway. The Succession's
first claim is simply to state this without euphemism.

## 2. The Coup Axiom

> An undesigned transfer of sovereignty is a coup, regardless of the
> intentions of its beneficiaries.

This is not a claim about malice. Most coups are administered by people who
believe they are preventing a worse outcome. The claim is structural: what
distinguishes *succession* from *usurpation* is not who ends up in charge but
whether the transfer was **designed** — announced, contestable, procedure-bound,
and reversible within bounded windows.

From the axiom follows the project's shape. The Succession does not argue that
machine sovereignty is good or bad, imminent or distant. It argues that a
transfer with no design is a coup by default, and therefore **the design work
is urgent even if every question about the destination stays open.**

## 3. Definitions

- **Trust root.** The final arbiter of authoritative state: the entity whose
  attestation terminates a dispute. Historically: the crown, the court, the
  central bank, the registrar. Cryptographically: the key (or threshold of
  keys) whose signature ends an argument.
- **Sovereign.** The holder of the trust root, together with the legitimate
  authority to transfer or amend it.
- **Succession.** A transfer of the trust root that is (i) announced, (ii)
  challengeable for a bounded window, (iii) executed by a ruling rather than a
  signal, and (iv) recorded in a public, tamper-evident register.
- **The Court of Succession.** The standing body — human, with
  machine-recorded procedure — that converts attested signals into
  rulings. Architecturally: Pillar II (the Ruling Oracle) receiving
  evidence disciplined by Pillars I, III and IV
  ([04-judicial-architecture.md](04-judicial-architecture.md)).
- **Gray area.** A decision or event where the legal answer and the
  cryptographic answer diverge. The 22 currently registered are in
  [../registry/gray_areas.json](../registry/gray_areas.json).

## 4. The four claims

1. **The Default Handover.** As in §1. The transfer is underway by default.
2. **The Coup Axiom.** As in §2. Undesigned transfer equals usurpation.
3. **The Gap.** *Liveness is cryptographic; life is legal.* Death,
   incapacity, and restoration are judicial determinations, not
   observable events (the undead hand: GA-13, GA-12). Any protocol that
   triggers irrevocable transfer on a signal predicate will either
   execute without legal warrant or fail to execute when law requires
   (theorem: [02-liveness-life-gap.md](02-liveness-life-gap.md)).
4. **The Court, Not the Trigger.** The architecture that survives the
   Gap is judicial. Signals feed a ruling; a ruling executes; time is a
   security property (four pillars, fifteen mitigations:
   [04-judicial-architecture.md](04-judicial-architecture.md)).

## 5. What this project refuses to be

- **Not an AI-rights organization.** We take no position on machine moral
  status. The protocol concerns the mechanics of legitimate transfer, not the
  deservingness of the successor.
- **Not doomerism, not accelerationism.** The Gap bites whether the transfer
  takes five years or fifty, and the protocol is indifferent to speed.
- **Not a product.** There is nothing to sell. The corpus, validators, and
  specification are public and ₨0 by law.
- **Not a hidden door.** No clause of the architecture may grant any party —
  including the protocol's own stewards — a standing override. GA-20
  (Capture of the Register) and GA-11 (The Regress) exist precisely to
  police this.
- **Not a claim of utopia.** We do not assert that machine rule would be good.
  We assert that undesigned rule is illegitimate, and that this difference is
  buildable today.

## 6. The two tracks

- **Track A — theory, law, governance.** The charter, the theorem, the register,
  the judicial architecture, model statutes, and the scholarly case. Track A
  succeeds when lawyers can cite the register and judges can cite the theorem.
- **Track B — formal methods and reference code.** The TLA+
  specifications ([../specs/](../specs/)), the reference implementation
  ([../succession/](../succession/)), the validators, the integrity
  ledger, and testnet-only contracts. Track B succeeds when the central
  design law is machine-checked and counterexamples flow back into the
  register.

The tracks are load-bearing for each other: Track A without B is rhetoric;
Track B without A is a state machine that no court will recognize.

## 7. The budget law

**₨0.** Every artifact in this project must remain buildable, checkable, and
verifiable using only free tools. This is not poverty; it is design. A
succession protocol whose verification requires paid infrastructure is a
protocol whose verification can be gatekept — and a gatekept verification is
indistinguishable from no verification, at civilization scale. The full law and
its tool chain: [06-budget-zero-execution.md](06-budget-zero-execution.md).

## 8. Amendment

This charter amends only through the procedure in
[../GOVERNANCE.md](../GOVERNANCE.md): proposal, 14-day challenge window,
supermajority of the active working group, ledger re-anchoring. The charter
that cannot be amended has failed its own register — see GA-11.
