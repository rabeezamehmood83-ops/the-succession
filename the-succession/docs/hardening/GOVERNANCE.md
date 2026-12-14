# The Succession — On-Chain Judiciary & Governance

The protocol's hardest insight: **you cannot code your way out of succession disputes,
because the disputes are legal facts.** The answer is not a better timer; it is a
judiciary — placed on-chain for verifiability, bound to real courts for legitimacy,
and contestable by design.

---

## 1. Why a Judiciary at All

Every failure in Family A of the test corpus is, at root, a missing *decision forum*:

- QuadrigaCX: nobody could decide "is the CEO dead, and who may act" on any verifiable
  record, so ~$190M (reported) froze for years and the estate dissolved into litigation
  and fraud findings.
- Parity: one operator, one `kill()` call, no forum, no pause, 513k ETH frozen forever.
- RUFADAA friction: statutes exist, custodian ToS conflict, and there is no shared
  record both can read.

A forum that (a) renders on-chain, (b) reads court documents, (c) can be contested and
appealed, and (d) writes precedent, converts all of these from *freezes* into
*proceedings*.

## 2. The Four Pillars

### P1 — Jurisdiction-Anchored Registration
Every estate is commissioned with a **jurisdiction pin**: the governing law(s) and
court(s) named at commissioning, hash-anchored in the intent root. The judiciary hears
only matters consistent with the pin. *Kills jurisdiction shopping* (`GA-02`) without
denying any estate its right to choose its law.

### P2 — Challenge-First Adjudication
No ruling without an open contest window (W) and posted evidence bonds. Any person
with standing — beneficiary, heir, guardian, or the sovereign returning from the
allegedly dead — can force a hearing by bonding. Bad-faith contests forfeit the bond
to the estate. *Kills contest spam* (`GA-15`) while keeping the gate open for genuine
objection.

### P3 — Layered Panel with Disjoint Quorums
Panel of judges ( design: 5, decisions at 3-of-5). Settlement certificates
(`QC_settle`) and emergency accelerations require a judiciary quorum **disjoint** from
the guardian quorum that initiated. Appeals go to a fresh 5-of-7 drawn excluding the
first panel. *Kills quorum-capture and emergency-clause abuse* (`GA-10`, `GA-07`).

### P4 — Transparent Precedent Ledger
Every ruling, contest, certification, and clawback is written to an append-only,
hash-chained **precedent ledger** bound into the registry. Rulings cite prior rulings.
Future courts, auditors — and future machine executors — read the same record.
*Builds legitimacy under asymmetry* (Verification Gap OP3) and directly attacks the
Standing Problem (`GA-01`): the ledger is the seed corpus of machine-era succession law.

## 3. Charter (, condensed)

1. **Membership.** Initial panel: 5 members, staggered 2-year terms, max 2 consecutive
   terms. Members must disclose conflicts; recusal is mandatory and logged.
2. **Competence.** Rulings are valid only within a pinned jurisdiction; an out-of-pin
   ruling is void and itself a precedent entry (a court that rules out of pin has its
   ruling recorded as void — publicly).
3. **Procedure.** Contest → evidence bond → hearing window (Δcourt) → ruling → appeal
   window (14 d) → execution. Emergency acceleration (threat of imminent loss):
   requires 4-of-5 judiciary AND a post-hoc full review within 7 days, else auto-reversal.
4. **Amendment.** This charter changes only by: 90-day open comment → panel 4-of-5 →
   guardian-set ratification k-of-n → effective at a published future height (no
   retroactivity, ever).
5. **Sunset/Secession.** If the panel ever fails to produce a ruling within 2×Δcourt
   for three consecutive matters, estates automatically gain the right to re-pin to an
   alternative judiciary (competition is the ultimate mitigation for the Emergency Clause
   Paradox and for capture).
6. **Machine participation.** Machine executors have standing to *file* and to
   *request review* where the estate documents grant it. They never vote on the panel.
   (The successor class inherits accountability machinery, not governance power —
   Verification Gap OP3.)

## 4. The 15 Mitigations (working-group contributions, mapped)

| Mitigation | Name | One-line mechanism | Addresses (register IDs) |
| --- | --- | --- | --- |
| MITIGATION-01 | Life-Gap Gate | Silence initiates; only LCE settles | GA-01, GA-04 |
| MITIGATION-02 | Jurisdiction pin | Law chosen and anchored at commissioning | GA-02 |
| MITIGATION-03 | Statute bridge | LCE registry accepts only instrument types named by pinned law | GA-03 |
| MITIGATION-04 | Plain-language intent | Intent documents must be human-readable + hash-locked; unreadable ⇒ void | GA-05 |
| MITIGATION-05 | Refusal clause | Sovereign may pre-register refusal of specific successors; refusal beats will | GA-05 |
| MITIGATION-06 | Identity continuity rule | Sovereignty follows the *continuing intent*, not the key material | GA-06 |
| MITIGATION-07 | Dual disjoint quorums | k₁ ≠ k₂ sets for initiate vs settle | GA-07 |
| MITIGATION-08 | Schism protocol | On contested sovereignty, assets split per intent root; no faction gets all | GA-08 |
| MITIGATION-09 | Preemption register | Public notice of pending succession; preemptors must bond and prove | GA-09 |
| MITIGATION-10 | Emergency super-quorum | Emergency = 4-of-5 judiciary + 7-day auto-review | GA-10 |
| MITIGATION-11 | Anti-regress base case | Guardian succession recursion capped at depth 1; deepest layer defaults to court | GA-11 |
| MITIGATION-12 | Dead-hand release valve | Sovereign may pre-authorize voluntary exit with 30-day irrevocable notice | GA-12 |
| MITIGATION-13 | Guardian re-commissioning | Annual guardian liveness attestation; silent guardians auto-replaced from standby set | GA-13 |
| MITIGATION-14 | Simultaneous-death rule | Evidence-based temporal ordering via LCE; default to per-intent branches | GA-14 |
| MITIGATION-15 | Contest bonds | Standing requires bond; forfeit on bad faith | GA-15 |

(MITIGATION-01–15 were co-designed with the working group against the first 15 gray areas;
register entries GA-16..GA-22 track open areas with design-level — not yet
protocol-level — responses.)

## 5. The Precedent Ledger (specification sketch)

```
record := {
  estate_id, matter_id, pin, matter_type (contest|certify|clawback|...),
  evidence_hashes[], ruling, reasoning_digest, panel_members[],
  cites[matter_id], appeal_of (matter_id | null), timestamp, sigs[]
}
chain: record_hash := H(prev_hash || canonical(record))
```

Properties: append-only (enforced by registry contract), publicly readable, cited-by
index for future case-law queries. This ledger is the project's long-game artifact:
in 30 years it is either the evidence base for the first machine-era succession
jurisprudence, or the evidence base for why the experiment failed. Both are valuable;
silence is not.

## 6. Failure Modes of the Judiciary Itself

- **Capture** → competition (§3.5), appeals, term limits, public reasoning digests.
- **Latency death** (rulings never come) → auto-repin right (§3.5).
- **Illegible rulings** (courts can't read on-chain text) → every record carries a
  court-ready rendering (human-readable annex + hashes), designed with the statute
  bridge (MITIGATION-03) in mind.
- **The judiciary becomes the single point of failure** → the protocol's terminal
  states degrade to ordinary courts: any estate can be wound down in the pinned
  jurisdiction using the ledger as evidence. The on-chain judiciary is an accelerator
  and a legitimacy engine — never a mandatory choke point. This is the C3 corollary in
  governance form.
