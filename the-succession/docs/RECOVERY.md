# Recovery & Key Custody ( — the operations layer of the theorem)

The theorem (`docs/02-liveness-life-gap.md`) says: *liveness is cryptographic, life is
legal.* This document is the operational half of that discipline — the custody profile a
personal-scale principal runs, using only primitives already in the corpus.

## The discipline

> **Signals open cases. Rulings close them. Custody substitutes for neither.**

A heartbeat miss is a *signal* — `succession/liveness.py` observes it and nothing more. A
stored key is *custody* — possession is not will (S3-type coercion) and not authority. The
engine enforces this structurally: `effect()` accepts only a RulingOracle-issued life
ruling (M-11, Ruling-Only Effect — "Theorem 1 as code"), and no constructor anywhere
derives lawful life-status from signals (`NoSilentCoup`, machine-checked).

## Shard profile (2-of-5, paper only)

The primitive exists: `succession/primitives/shamir.py` (`split_secret`,
`combine_shares`). The recommended personal-scale custody profile:

| Shard | Custodian | Loss impact |
| --- | --- | --- |
| 1 | Principal's paper register | none (redundant) |
| 2 | Quorum vault (rotating custodian) | recoverable via quorum construction (GA-06/07 discipline) |
| 3 | Designated forum A — sealed filing | recoverable by court order |
| 4 | Designated forum B — sealed filing | recoverable by court order |
| 5 | Successor's sealed envelope | recoverable at the next epoch (M-07 pinning) |

Rules: shards are generated offline, by hand, on paper. They are never typed, scanned,
photographed, or transmitted. Any two reconstruct; any one is useless. The cost is ₨0 and
the security property is that no digital copy exists to leak (GA-21 evidence poisoning has
no digital evidence to poison at this layer).

## Recovery procedure

1. **Case opens.** Signals, a contest, or a court action — the opening mechanism is
   deliberately plural; what is singular is the closing mechanism.
2. **Standing is checked, not assumed.** Filings from unregistered parties are rejected at
   intake (M-01, Standing Registry & Bond).
3. **The ruling layer rules.** For rekeying, the RulingOracle path is the same as for any
   life ruling; conflicting or reversing rulings need a panel of at least three distinct
   judges (M-12, Plurality Requirement).
4. **Shards reconstruct under the ruling.** 2-of-5 combine; rekeying happens at a
   ceremony; the new quorum root, key commitment, and register digest are pinned at arming
   (M-07, Epoch Pinning).
5. **The log records it.** `succession/log.py` hash-chains the event; the corpus ledger
   discipline (`make ledger-verify`) is the same rule applied to this repository itself.

## Disaster table

| Disaster | Detection | Response |
| --- | --- | --- |
| Shard lost | annual shard audit | re-split from remaining shares; no protocol state change |
| Quorum member lost | drill + notice | quorum re-construction under the epoch pin; selection discipline per GA-06/07 |
| Judge capture suspected | plurality drill | M-06 structural separation + M-12 panel; dissent recorded |
| Anchoring institution collapses | schism alarm / silence | M-14 Re-anchoring Rule: ≥ 1 surviving pillar + fully verified log (GA-19, the Orphaned Epoch) |
| Two rulings conflict | panel divergence | M-12 plurality; schism alarm bounds dual recognition (M-08) |
| Principal alive after execution | any notice | the worst case: rollback collides with reliance (GA-22) — bare rollback is blocked while reliance stands (M-15); compensation needs a ruling, and pricing has no protocol answer, honestly open |

The last row is the honest one: a wrongly executed succession is designed to be
*contestable-by-ruling*, not *preventable-with-certainty*. That is Verification Gap OP-1
stated in a table row.

## What recovery deliberately does NOT include

- **No dead-man auto-execution.** No timeout anywhere drives `effect()`. The corpus
  demonstrates the anti-pattern instead: `specs/LivenessGap.tla` models the naive
  signal-based protocol and TLC finds the dead hand — kept, by construction, as the
  theorem's machine-found demonstration (`specs/RESULTS.md`).
- **No multi-sig substitute for courts.** m-of-n signatures are custody operations, not
  rulings.
- **No cloud vaults, hardware-wallet ceremonies, or encrypted drives.** All rejected as
  either ₨0-law violations (docs/06) or digital leakage surfaces.
