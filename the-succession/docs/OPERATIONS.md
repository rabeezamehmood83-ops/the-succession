# Operations & Runbook ( — the ceremony layer)

The theorem fails operationally before it fails mathematically. This runbook describes how
a principal runs the machinery the corpus already implements (`succession/`), using paper,
courts, and the log — nothing paid, nothing online.

## Ceremony runbook (arming / re-arming an epoch)

Pre-ceremony (T–30 days):
1. Mitigation the asset scope and the governing venue — pinned once, at construction (M-02,
   Jurisdiction Registry; GA-16 dual-residency split rules where assets cross borders).
2. Select the guardian quorum under structural separation: the quorum selector is never
   the successor (M-06; GA-06 Ship-of-Theseus, GA-07 Quorum Selection).
3. Where statute demands human authorization, identify the authorized human officers who
   can sign bounded warrants (M-03; GA-03, GA-12 dead-hand overreach).
4. Name the emergency pathway *with its sunset* — mandatory expiry at invocation, capped
   horizon (M-09; GA-09/GA-10). If a step cannot carry a sunset, delete the step.
5. Draft the comprehension attestation the successor will sign: a canonical summary of the
   duties it accepts (M-04; GA-04 Incomprehensible Consent).

Day of ceremony:
6. Generate shards on paper, offline, by hand (profile in [`RECOVERY.md`](RECOVERY.md)).
   No cameras, no keyboards.
7. Arm the epoch: pin the quorum root, the succession-key commitment, the register digest,
   and the legal basis (M-07, Epoch Pinning — GA-20 capture of the register is answered by
   pinning the digest, which is also what `ledger/genesis.json` does for this corpus).
8. Successor signs the comprehension attestation; unsigned or absent summaries block
   `effect()`.
9. Anchor the ceremony in the hash-chained log (`succession/log.py`); witnesses are
   recorded in the paper register, never in any public corpus.

Post-ceremony:
10. Schedule the drill calendar (below); record the arming in whatever record the venue
    requires (M-03 warrants where statute demands them).

## Drill calendar

| Drill | Frequency | What it tests |
| --- | --- | --- |
| Signal drill | annual | a heartbeat is intentionally stopped; verify a case opens and can be closed only by a RulingOracle ruling (`succession/liveness.py`, `life.py`) |
| Quorum drill | annual | quorum reconstruction from pinned root; selector ≠ successor re-verified |
| Capacity drill | annual | symmetric capacity re-attestation (M-13; GA-15 — mid-epoch the *principal* may lose competence, and the successor's own monitoring is inside the threat model) |
| Sunset drill | biennial | emergency veto exercised and expires on time; auto-revert of unreviewed seizures (`ProvisionalBounded`, `EmergencyPowersExpire` — machine-checked) |
| Re-anchoring drill | every 5 years | anchor institution fails; ≥ 1 surviving pillar + verified log restores the epoch (M-14; GA-19) |
| Reliance drill | every 5 years | third-party reliance registration exercised; bare rollback correctly blocked (M-15; GA-22) |

## Rotation schedule

- **Annual:** quorum composition review; officer warrant validity (M-03).
- **Per epoch:** re-arming re-pins all anchors under current cryptographic assumptions
  (GA-21 evidence expiry; future cryptanalysis is a named adversary in
  [`THREAT-MODEL.md`](THREAT-MODEL.md)). Rotation is itself a succession event and goes
  through the ruling path — never a shortcut.

## Incident classes

| Class | Trigger | Response |
| --- | --- | --- |
| OP-1 | Signal fired, principal demonstrably alive | ruling voids the case; the false-positive rate is recorded — it is data for the theorem's corollaries (docs/02) |
| OP-2 | Contested case | challenges run the adversarial court process (P-III); quorum captor patterns (bribed, rented, stacked judges) answered by M-06/M-12; dissent is recorded, never suppressed |
| OP-3 | Schism | duplicate seat claims rejected at quorum construction; a second effect for one epoch trips the schism alarm (M-08); dual recognition stays bounded |
| OP-4 | Hostile institution (court order vs. executing assets) | S4 (`docs/03`, The Custodian's Quiet Coup) as design test: declared compliance posture per the pinned venue (M-02); the protocol litigates, it never self-executes against a ruling |

## Operational invariants (checklist before any ceremony or drill)

- [ ] Every path a signal could take to `effect()` passes through the RulingOracle (M-11).
- [ ] Every emergency power invoked today carries its sunset (M-09).
- [ ] Every artifact produced today enters the hash-chained log; anchors are pinned (M-07).
- [ ] False positives and delays are recorded — they are the theorem's evidence corpus
      (COMPLETENESS-AUDIT.md, required item 5).
