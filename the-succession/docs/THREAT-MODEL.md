# The Succession — Threat Model

*. Assets, trust boundaries, adversary classes, and the guard
that stops each one. Engine guards are tagged with their gray-area IDs
(FR-12); layer-2 invariants are tagged INV1–INV10.*

## 1. Assets

| Asset | Where it lives | Compromise effect |
|---|---|---|
| Epoch succession key | nowhere — Shamir-split at engine construction; only a SHA-256 commitment is kept | total authority if reconstructed *and* paired with legal gates |
| Guardian shares | k-of-n seated guardians, multi-jurisdiction | threshold reconstruction (GA-07 gates who may present) |
| Key commitment | published (`_key_commitment`) | wrong/garbage shares fail it (INC-13, layer-2 INV7) |
| Succession log | hash-chained, verified after every operation | silent history rewrite detected (`log.verify`, GA-08/GA-20 rely on it) |
| Gray-area register | pinned by digest at engine construction | mutation blocks `effect` (GA-20) |
| Ruling history | RulingOracle, court-sealed, immutable | forgery requires the court key; reversal requires a panel (GA-14) |
| Heir consent | successor's co-signed duties summary (GA-04) | stale/foreign keys useless at `effect` |
| Reliance ledger | third-party reliance registered at effect | bare rollback blocked (GA-22) |

## 2. Trust boundaries

1. **Crypto ⇄ Legal (the theorem).** No code path synthesizes life-status
   from liveness signals (`derive_life_status` always raises GA-13;
   `RulingOracle` accepts no signal type). Conversely, rulings create no key
   material: reconstruction is a separate quorum ceremony.
2. **Guardians ⇄ Authority.** Guardians hold shares, never authority:
   threshold signatures arm (GA-07), but `effect` additionally demands
   warrant, ruling, comprehension, evidence, personhood (INC-09: five
   *stolen* keys honestly pass the threshold and still lose).
3. **Court ⇄ Protocol.** Only oracle-registered courts speak (GA-11/GA-02);
   venue is pinned for life (GA-02); single judges cannot reverse history
   (GA-14).
4. **Successor ⇄ Selection.** The successor can never select its own quorum
   — enforced in the engine constructor (GA-18).
5. **Principal ⇄ Monitoring.** Monitoring is symmetric: the principal's
   capacity evidence lapses unless re-attested (GA-15); silence is never
   read as consent to be succeeded.

## 3. Adversary classes and guards

| ID | Adversary | Capability | Engine guard | Layer-2 check |
|---|---|---|---|---|
| T1 | Key thief | steals principal/heir keys | comprehension signature (GA-04), warrant officer identity (GA-03) | STALE_OR_INVALID_HEIR_KEY (INV1) |
| T2 | Colluding guardian subset | holds k shares | threshold ≠ authority: effect gates still apply (GA-03/04/13) | quorum_without_ruling (INV1/INV4) |
| T3 | Jurisdiction shopper | files in a friendly forum | venue pinned (GA-02) | forum_locked (INV8) |
| T4 | Schismatic court | rival ruling / double effect | oracle registration + panel (GA-14), double-effect schism (GA-08) | INV6/INV10 |
| T5 | Emergency abuser | open-ended or forced transfer | mandatory capped expiry, sunset auto-revert (GA-09/10) | INV3 |
| T6 | Panel capturer | buys the judiciary | deterministic selection, selector ≠ successor (GA-18), bonds (GA-01) | nullity backstop |
| T7 | Evidence forger | poisons the record | ≥2 independent sources (GA-21), register pin (GA-20) | INV10 |
| T8 | Coercive state | seizes shards, orders rollback | root leak recorded honestly; authority still gated; bare revert blocked against reliance (GA-22) | INV2 |

**Residual risks stated honestly** (register-recorded tradeoffs, not solved
problems):

- *k-subset seizure leaks the epoch key* (T8/GA-20 in layer-2 G20): sharding
  protects authority, not confidentiality against a seized quorum. Depth:
  guardian diversity, per-epoch rotation (GA-06), and the fact that a leaked
  key without the legal conjunct transfers nothing *in protocol*.
- *Shard destruction / re-anchoring*: total institutional collapse has no
  in-protocol answer (GA-19 — honestly OPEN→MITIGATED); reversal against
  reliance needs a compensation ruling whose pricing has no protocol answer
  (GA-22 — MITIGATED).
- *A captured court that follows every procedure* is indistinguishable from
  a legitimate one — by design; procedure is what a protocol can bind.
- *Unanimous multi-heir holdouts* (layer-2 G09) deadlock visibly instead of
  being bypassed.

## 4. Out of scope

- Operational security inside guardian organizations (see
  `docs/OPERATIONS.md`, `docs/RECOVERY.md`).
- Ledger/consensus integration and canonical ordering of concurrent events
  (`contracts/`, `specs/` are the bridge work).
- Legal recognition of AI successors (GA-16 is an input, not a decision).
- Side-channel attacks on primitives; production must use audited
  cryptography (`succession/primitives/` is deliberately tiny).
