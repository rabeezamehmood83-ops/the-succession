# The Succession — Protocol Specification (Vertical Deep Dive, )

Document status: NORMATIVE for the reference implementation (`simulation/ref_succession.py`)
and the formal draft (`specs/succession.tla`). Where the three disagree, this document
wins, and the disagreement is a bug to file.

---

## 1. Object of the Protocol

The Succession transfers **control authority over a trust root**. A trust root is any
asset or capability whose control is gated by a secret or a governance right:

- signing keys (hot/cold wallets, validator keys, HSM master keys),
- smart-contract admin rights (upgrades, pausers, oracles),
- custody accounts and their credentials,
- model weights and training infrastructure credentials (the machine-intelligence case),
- DNS/domain control, device attestation roots, notary identities.

The protocol does **not** transfer ownership. Ownership is a legal relation that only
courts and statutes can move (`docs/LEGAL.md`). The protocol transfers the *capability
to act* — and is designed so that the transfer of capability becomes evidence in, not a
bypass of, the transfer of ownership.

---

## 2. Actors

| Actor | Count | Powers | Constraints |
| --- | --- | --- | --- |
| **Sovereign** (Settlor) | 1 | Emits heartbeats; amends intent root; revokes; returns | Cannot settle unilaterally even when alive-and-silent (anti-coercion) |
| **Guardians** | n (recommend 5–9) | Co-sign initiation and settlement (quorum k) | Two *disjoint* quorums by default (initiation ≠ settlement) |
| **Beneficiaries / Claimants** | ≥1 | Submit claims; contest; receive after finality | Must present LCE-linked evidence |
| **On-chain Judiciary** | panel, initially 3-of-5 | Certify legal findings (LCE); resolve contests; order clawback | Bound by jurisdiction pinning; rulings are public precedent |
| **Executors** (may be machine) | ≥1 | Execute settlement transactions | Intent-verification mandatory (blind-signing defense) |
| **Adversary** | — | Everything else | Modeled explicitly in `THREAT-MODEL.md` and every test scenario |

The executor may be a machine intelligence. That is the point: the protocol's
interface to executors is *machine-verifiable* (intent root, LCE pointer, quorum
certificate), so a future non-human executor can obey the law of the estate without
trusting any human's assertion.

---

## 3. First-Class Objects

1. **Intent Root** `IR` — a Merkle root over the estate's intent documents (who inherits
   what, under which jurisdiction, with which contest rules). Committed at commissioning;
   amended only by sovereign's signed transaction. *Settlement transactions must embed
   the intent-document proof they execute under.* This is the blind-signing defense.
2. **Heartbeat** `HB(t)` — sovereign's signed liveness signal, anchored on-chain (hash
   only; contents private). Re establishes `last_beat`.
3. **Silence** — the derived state `t − last_beat ≥ D`. A *signal*, never a verdict.
4. **Legal Certification Event (LCE)** — the only settlement-enabling legal fact:
   (a) a registered probate/death/incapacity instrument, or (b) a judiciary ruling,
   imported on-chain with pointer to court record + contest window. **The LCE is the
   bridge between liveness (cryptographic) and life (legal)** — the load-bearing
   member of the Liveness/Life Gap Theorem.
5. **Quorum Certificates** — `QC_init` (k₁ distinct guardian signatures initiating
   proceedings) and `QC_settle` (k₂ distinct signatures settling), with optional
   disjointness between the two guardian subsets.
6. **Escrow Receipt** — settlement moves assets into escrow for finality window F;
   heirs withdraw after F unless clawback is ordered.

---

## 4. Lifecycle State Machine

```
                 HB(t) sovereign heartbeat (any pre-settled state)
                        │ resets last_beat, clears sigs/cert
                        ▼
   ┌────────────┐ ┌────────────┐ t−last_beat ≥ D
   │COMMISSIONED├─►│ ACTIVE │───────────────┐ (signal only)
   └────────────┘ └─────┬──────┘ ▼
        │ IR committed │ ┌──────────┐
        │ │ HB(t) │ SILENT │◄──── silence is
        │ └────────────────►└────┬─────┘ a signal,
        │ │ not a verdict
        │ QC_init (k₁ sigs) │
        │ ▼
        │ ┌────────────┐ any party
        │ │ INITIATED │◄─── contests
        │ └────┬───────┘ (evidence bond)
        │ contest window W │
        │ ┌─────── sovereign returns ─┤
        │ ▼ ▼
        │ ┌──────────┐ no contest ∧ LCE ┌───────────┐
        │ │ RECOVERED│◄── denied by court │ CONTESTED │── judiciary
        │ └──────────┘ └─────┬─────┘ ruling
        │ ▼
        │ ┌───────────┐
        │ QC_settle (k₂) │ CERTIFIED │
        │ └─────┬─────┘
        │ ▼
        │ ┌───────────┐ clawback window
        │ │ SETTLED │── (judiciary only)
        │ └─────┬─────┘
        │ escrow F ▼
        │ ┌───────────┐
        └─────────────────────────────────────────►│ FINALIZED │ irreversible
                                                   └───────────┘
```

**The single most important line in the diagram:** the arrow from SILENT can only be
crossed *twice* — once into INITIATED (cryptographic, by guardians) and once into
CERTIFIED (legal, by the judiciary). There is deliberately **no edge from SILENT to
SETTLED**. That missing edge is the Liveness/Life Gap Theorem, drawn.

---

## 5. Parameters

| Param | Meaning | default | Range tested | Rationale |
| --- | --- | --- | --- | --- |
| k | quorum for each certificate | 3 | 2–4 | k−1 colluders resisted; k too high → guardian death kills estate (Type II risk) |
| n | guardian count | 5 | 3–9 | collusion fraction n must survive ≪ n/2 |
| D | silence threshold to *initiate* | 90 d | 30–180 | Short D → false starts; long D → estate hostage to the silent period |
| W | contest window | 30 d | 14–30 | Long enough for notice to reach beneficiaries on other continents |
| F | finality escrow | 30 d | 7–30 | Fraud reversal horizon (rollback semantics, OP 2) |
| C | clawback window (judiciary-only) | 90 d | — | Late-return remedy without making estate eternally reversible |
| Δcourt | judiciary latency allowance | 30 d | — | Imported into the recovery bound T_max |

**Recovery bound (tested as Property P6):**

```
T_max = D + W + Δcourt + F
```

Any legitimate claimant with an intact quorum and a cooperative court recovers within
T_max *measured from lawful initiation* (the moment guardians may first file, i.e. the
silence threshold); assuming prompt initiation at the threshold, this is T_max from the
last heartbeat. The test suite asserts this on every configuration.

**Security frontier (tested as Property P7):** the protocol resists up to k−1
compromised/colluding guardians *by signatures alone*; with the LCE gate, an adversary
controlling fewer than k keys cannot settle even in collusion with a forged UI, because
intent re-verification fails. The frontier is k−1; the sweep report shows the
security-vs-latency Pareto across (k, n, D, W, F).

---

## 6. Dispute Procedure (what actually happens, step by step)

1. **Silence begins.** Anyone can observe `t − last_beat ≥ D`.
2. **Initiation.** k₁ guardians post `QC_init`. Contest opens, W days, notice emitted.
3. **Contest.** Any beneficiary/heir posts evidence bond; judiciary schedules.
4. **LCE.** Court instrument registered or judiciary rules. Certify or deny.
   Deny ⇒ RECOVERED (sovereign alive/incapacity ended) — the protocol must be able to
   *be wrong and say so*.
5. **Settlement.** k₂ guardians post `QC_settle` referencing the intent-document proofs.
   Assets move to escrow.
6. **Finality.** F days elapse uncontested ⇒ FINALIZED. Clawback ordered within C ⇒
   reversed per judiciary instruction.
7. **Execution.** Heirs (or their machine executors) withdraw; the withdrawal includes
   the LCE pointer, making the chain itself the future evidence base.

Every artifact of steps 1–7 is on-chain and forms a **precedent record** — the raw
material of `GA-01`'s eventual answer (what does legitimate machine-era succession law
look like when a court finally asks).

---

## 7. Reference Implementation Notes

`simulation/ref_succession.py` implements this state machine as an event-driven
simulator:

- `Config` — the parameter vector above.
- `run_scenario(events, cfg, mode)` — three modes:
  - `historical`: no protocol; causal classification rules map documented root causes
    to documented outcomes (Family A: does our *model of history* match history?),
  - `naive_dms`: silence timer + threshold keys, no LCE (Family B: the theorem's
    predicted failure, demonstrated),
  - `protected`: full protocol (Family C: prevention and bounded recovery).
- Properties P1–P7 are checked inside the engine on every run (self-checking);
  `tests/families/run_tests.py` asserts them across the corpus and the sweep.

## 8. Simplifications (honest limits)

1. Heartbeats are modeled as discrete events; no network-layer liveness analysis.
2. The judiciary is modeled as a trusted-but-contestable oracle with latency Δcourt
   and unforgeability of rulings; *capture of the judiciary* is out of model and
   tracked as a residual risk in `THREAT-MODEL.md` §6.
3. Cryptography is abstract (signatures verify or not; no post-quantum analysis yet —
   `GA-21`).
4. Privacy is coarse: on-chain artifacts are hashes/pointers; full zero-knowledge
   beneficiary privacy is EXTRA (audit dimension 8), not part of the core protocol.
5. Single-estate scope: cross-estate interactions (shared guardians, cascading
   estates) are `GA-08` and future work.
