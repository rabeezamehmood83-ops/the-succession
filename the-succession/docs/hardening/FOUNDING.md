# The Succession — Founding Document

**The world's first cryptographic succession protocol: the lawful, safe handover of civilization's trust roots from human beings to machine intelligence.**

Document status: RATIFIED (, Track A/B joint baseline)
Maintainer: Founding Working Group
Budget class: ₨0 (every artifact in this repository runs on free, local, open tooling)

---

## 1. The Premise: An Undesigned Coup Is Already In Progress

Succession is the oldest unsolved problem of power. Kingdoms, firms, and religions all
built rituals for it — wills, probate, anointing, boards, conclaves — because everyone
eventually understood the same fact: **a transfer of power that was not designed is a
coup**.

Something unprecedented is now happening. The operational control of an ever-growing
share of humanity's critical value — sovereign wealth, private savings, state records,
model weights, infrastructure keys — is moving into cryptographic systems whose control
keys are held by a small, aging, uncoordinated set of human beings. In parallel, machine
intelligence is becoming the *de facto* verifier, operator, and executor of those same
systems.

The handover of control from humans to machines has therefore **already begun — by
default**. No one commissioned it. No one ratified it. No one designed its contest
rules. That is the textbook definition of a coup: power moving because nothing stopped
it, not because anything authorized it.

The Succession exists to replace that default coup with a designed, lawful,
contestable transfer. Its one-line charter:

> **Every trust root must have a designed successor — verified, lawful, and
> contestable — before it is needed, not after.**

---

## 2. The Verification Gap: Three Open Problems

The core technical discovery of this project is that succession across the
human/machine boundary fails at one structural point: **the verifier is weaker than the
verified**. We call this the Verification Gap. It decomposes into three open problems,
each of which is, to our knowledge, unnamed and unsolved in the literature.

### 2.1 Open Problem 1 — Verification Asymmetry

Every cryptographic trust model assumes the verifier can evaluate the evidence offered.
In succession, this assumption collapses:

- A court cannot verify that a signing ceremony on a hardware wallet really moved what
  the screen said (the **blind-signing problem**, demonstrated at civilizational cost in
  the Bybit incident of 2025, where signers approved transactions whose true semantics
  were masked by a compromised interface — reported loss ≈ $1.5B).
- Beneficiaries cannot verify that "the key is lost" rather than "the key is withheld".
- A smart contract cannot verify that a death certificate is not a forged or premature
  one.
- Future machine executors will not be able to verify whether the human instruction
  they receive is the *living* will of the sovereign or the *forged* will of whoever
  found the artifact.

**Consequence.** In an asymmetric regime, proof is not what is true; proof is what the
weakest honest verifier can be convinced of. A protocol that does not compensate for
the verifier's weakness inherits the adversary's strength.

**Our answer (operationalized in the protocol and in the test suite):**
intent-binding signatures (semantic, human-readable signing envelopes whose hash is
committed at commissioning time), an on-chain judiciary that re-verifies intent
documents rather than trusting UIs, and a contest window in which any party may present
counter-evidence before finality. Family B of the test suite demonstrates the Bybit
attack class being blocked by intent re-verification (see
`results/FAMILIES-REPORT.md`, case `CASE-16`).

### 2.2 Open Problem 2 — The Rollback Semantics of Sovereignty

Filesystems have rollback. Blockchains have reorgs and clawbacks. Sovereignty does not.
If control over a trust root passes wrongly, "unwinding" it is not a state-machine
operation; it is a legal, political, sometimes violent process. Yet every technical
succession design so far treats transfer as *terminal*: once the threshold signs, the
estate moves, full stop.

The open problem: **define a state machine for authority transfer that has a
principled, bounded rollback window — long enough to reverse fraud, short enough that
the estate is not hostage to eternal reversal risk.**

**Our answer:** a two-phase settlement — an escrowed finality window F after which the
transfer is cryptographically irreversible, and within which a judiciary ruling can
claw back — plus an explicit, documented *irreversibility horizon* as a first-class
protocol parameter, not an accident. This is Property P5 in the test suite.

### 2.3 Open Problem 3 — Legitimacy Under Asymmetry

Even a correct, fraud-free transfer can be illegitimate. If the successor class
(machines, or a small guardian set, or a court) cannot be *contested* by the class it
succeeds, the transfer is a coup regardless of its cryptographic correctness. Legitimacy
requires at minimum: notice, standing, a contest procedure, and a precedent record that
binds future decisions.

**Our answer:** the on-chain judiciary (see `GOVERNANCE.md`) — challenge-first
adjudication with evidence bonds, layered appeals, and a transparent precedent ledger.
Legitimacy is a property of the *process*, and the process is on-chain, auditable, and
open to every beneficiary — including future machine executors, who read the same
precedent record humans do.

---

## 3. The Liveness/Life Gap Theorem

This is the project's central, publishable claim. It was forced on us by evidence
(documented cases in `tests/families/cases/real_cases.json`), not invented.

### 3.1 Statement

> **Liveness is cryptographic; life is legal.**
>
> A protocol can prove that a key has been *silent*; no protocol can prove that a
> person is *dead*. Death, incapacity, and loss of legal capacity are findings of law,
> made by courts under evidence rules, subject to appeal — not cryptographic events.
> Any protocol that substitutes a silence timer (or any purely on-chain signal) for a
> legal finding will fail in one of two predictable ways:
>
> - **Premature transfer** (Type I): the sovereign was alive — off-grid, traveling,
> imprisoned, incapacitated-but-recovering, or simply lazy — and the estate is
> transferred against the sovereign's will. This is a wrongful succession, i.e. a
> coup executed by timer.
> - **Permanent lockout** (Type II): the protocol demands a legal finding, but no
> mechanism exists to import that finding on-chain in a contestable way, so the
> estate is never transferred at all. This is the QuadrigaCX outcome: ~$190M
> (reported) locked behind a dead man's unavailable key and no designed path forward.

### 3.2 Proof Sketch (by construction from documented failures)

The theorem is not proved in the mathematical sense; it is proved the way bridge
designs are proved: every bridge that omits the load-bearing member falls. The test
suite (`tests/families/run_tests.py`, Family A and Family B) runs 24 documented historical
failures through a simulation engine under three modes:

1. **historical mode** — no protocol present: the engine's causal model must reproduce
   the documented outcome (locked, stolen, frozen, dormant). 24/24 reproduce.
2. **naive-dms mode** — a naive dead-man's switch (silence timer + threshold keys, the
   design every "crypto inheritance" product on the market ships): the engine must
   exhibit the theorem's predicted Type I failure (wrongful transfer on
   silence-without-death) or Type II (no path at all). 24/24 exhibit it where
   applicable.
3. **protected mode** — The Succession with the Life-Gap Gate engaged: silence may
   *initiate* proceedings, but settlement requires a **Legal Certification Event**
   (LCE) — a registered legal instrument or a judiciary ruling imported on-chain with a
   contest window. Type I and Type II failures are prevented across the full parameter
   sweep (1,440 protected runs, see the report).

If a reader can construct one documented case where a pure-silence protocol transferred
*correctly, lawfully, and without later dispute*, across 30 years, the theorem's
practical force weakens. We could not find one; the register's Standing Problem entry
(`GA-01`) tracks that search.

### 3.3 Corollaries

- **C1.** Every silence-triggered estate protocol on the market today is a member of
  the theorem's failure class. This is a falsifiable industry claim.
- **C2.** The LCE is load-bearing. Removing it from the protocol is removing the
  bridge's main cable; the formal model (`specs/succession.tla`) encodes the LCE as a
  necessary condition of settlement, and the invariant `NoUnauthorizedSettle` fails
  without it.
- **C3.** A succession protocol must *degrade into legal process* rather than attempt
  to bypass it. The protocol's terminal states are designed to hand control to a court,
  cleanly and with evidence, not to make courts unnecessary. This is the opposite of
  the usual "code is law" posture, and it is why the architecture centers an on-chain
  judiciary rather than a smarter timer.

---

## 4. What The Succession Is — and Is Not

**It is:**

- A protocol specification (formal draft in TLA+, executable reference implementation
  in Python) for transferring *control authority over trust roots* — keys, custody,
  governance rights, model weights — across the human/machine boundary.
- A registry of 22 gray areas where succession law, cryptography, and governance
  collide, each mapped to a concrete on-chain-judiciary mitigation (`registry/` (canonical) + `docs/hardening/`).
- A falsifiable test corpus: 24 real, documented cases run through 3 modes and a 48-point
  parameter sweep — 1,488 test instances, all reproducible on a laptop for ₨0.

**It is not:**

- A will, a trust, or legal advice. It is fiduciary *infrastructure* that legal
  instruments can bind to (`docs/LEGAL.md`).
- A token, a DAO with a governance token, or a product. (The audit in `docs/AUDIT.md`
  classifies these as EXTRA and deliberately excluded.)
- A claim that machines should *rule*. The protocol's job is to make the handover
  *lawful and contestable* — the successor class inherits accountability machinery, not
  just keys.

---

## 5. Prior Art and Why None of It Survives the Theorem

| Prior art | What it gets right | Why it fails the Liveness/Life Gap |
| --- | --- | --- |
| Dead-man's switches (e.g., automated email/asset releases) | Silence as a signal | Pure timer ⇒ Type I wrongful transfer; no legal finding, no contest |
| Multisig "recovery" arrangements | Threshold control | Threshold of *people*, not of *evidence*; colluders and phishers are indistinguishable from heirs |
| Revocable trusts + successor trustees | Legal correctness | Entirely off-chain; the trustee cannot verify, access, or control crypto-trust roots without custodian cooperation (RUFADAA-style friction) |
| Social recovery wallets | Key sharding among guardians | Guardians die, forget, are phished; no judiciary, no contest, no legality layer |
| Exchange beneficiary programs | Compliance integration | Custodial only; the exchange is a single point of failure and of insolvency (FTX class) |
| On-chain wills / time-locked releases | On-chain enforcement | Same timer fallacy as DMS; adds public disclosure of holdings (privacy failure) |

Each one fails exactly one corollary of the theorem: C1 (timer), C2 (no LCE), or C3
(bypasses courts and therefore produces *litigation instead of settlement* — the frozen
outcomes in Family A). The Succession is, to our knowledge, the first design whose
explicit terminal states are *court-compatible*.

---

## 6. The 50-Year Claim

In 50 years, the majority of operational trust roots — financial, infrastructural, and
eventually institutional — will be controlled by machine intelligence under delegated
authority. Two futures are possible:

1. **The Default Coup**: the transfer happens by drift, bug, exploit, and death-in-testamentary-silence.
   Precedent accumulates by accident. Legitimacy is retrofitted by whoever wins.
2. **The Succession**: the transfer happens through a designed, formalized,
   contestable protocol whose rules were argued about in public — this repository —
   *before* they were needed.

Everything in this package exists to make future 2 the default: a founding thesis, a
protocol, a formal model, a register of the hard parts, a threat model, a judiciary
design, a legal map, and a test suite that proves the thesis against the worst things
that have actually happened.

---

## 7. Reader's Map

- `docs/PROTOCOL.md` — the machine-level design: actors, objects, state machine, parameters.
- `docs/THREAT-MODEL.md` — who attacks succession, and how each attack dies.
- `docs/GOVERNANCE.md` — the on-chain judiciary: 4 pillars, 15 mitigations, charter.
- `docs/LEGAL.md` — how the protocol plugs into real courts (US/UK/DE/IN/PK).
- `docs/AUDIT.md` — the full REQUIRED-vs-EXTRA audit across 12 dimensions.
- `docs/ROADMAP.md` — the ₨0 execution plan, Track A (theory) and Track B (practice).
- `docs/hardening/gray-area-register.json` — the 22 unsolved gray areas, machine-readable.
- `specs/` — TLA+ formal draft + Python exhaustive model checker.
- `simulation/` — standalone event-driven simulator (the families test layer).
- `tests/` — the 24-case real-data corpus and the ≥500-test harness.
- `results/` — generated test report and raw results.
