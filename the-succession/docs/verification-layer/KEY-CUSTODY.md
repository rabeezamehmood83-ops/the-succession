# Key Custody and Recovery

November 2026

Three public cases define the custody problem, and all three are in
`register/real-cases.json`:

- **Parity (2017)**: a shared library contract was suicide()d; ≈513,000 ETH
  froze forever. Custody that shares a single point of failure shares its
  death.
- **QuadrigaCX (2018-19)**: the sole keyholder died; the encrypted laptop
  kept its secret; ≈C$215M in claims across 76,000+ clients; years of
  litigation (and most of the shortfall was fraud, per the OSC -- custody
  failure and fraud compounded).
- **Howells (2013-2025)**: one discarded drive, 8,000 BTC, and a High Court
  that declined to help ([2025] EWHC 22 (Ch)). Courts recover what code can
  reach; they cannot order a destroyed root to work.

The mitigation (M-08) is a *custody ceremony*: architecture, not luck.

## 1. The Ceremony (genesis)

1. **Sharding.** The root key is split into N shards (default 5) under a
   K-of-N reconstruction threshold (default 3), using verifiable secret
   sharing so each custodian can verify its shard without reconstructing.
2. **Custodian diversity.** Shards go to custodians in distinct
   jurisdictions with no common supervisor (aligns with M-06); no custodian
   learns the identity of the others from the protocol itself.
3. **Witnessing.** The ceremony is witnessed and notarized: signed ceremony
   transcripts, shard fingerprints, and the reconstruction threshold enter
   the canonical registry as commitments (never as usable key material).
4. **Duress keys.** Separate duress keys exist for the root and the
   designated successor. Presenting one is indistinguishable from
   presenting the real key to an attacker -- but opens an alarm state:
   activation freezes, a quorum re-verification is scheduled, and the
   estate waits. Coercion gets the attacker a lock, not the estate.
5. **Dead-man schedule.** Root silence for S steps (default 3) pre-files
   the legal determination request. This starts the LEGAL clock early; by
   the theorem it cannot replace it.
6. **No single kill switch.** No shard, custodian, or contract may destroy
   the root's reconstruction path. (Parity's lesson, encoded as an
   invariant: the freeze of one shard must be recoverable by the others.)

## 2. Recovery Paths

| Trigger | Path | Vacancy cost |
| --- | --- | --- |
| Root dies | dead-man trigger -> legal determination -> shard quorum -> activation | legal floor + 1 step |
| Root incapacitated | guardianship-class determination -> alarm re-verification -> deputy activation under M-08 rules | legal floor + 1 step |
| One shard lost | K-of-N redundancy absorbs it (3-of-5 tolerates 2) | 0 steps |
| Successor coerced | duress key -> alarm freeze -> quorum re-verification | +1 review cycle, assets safe |
| Root revokes | M-09 ordering: revoke wins, shards rotated | 1 step |
| Root unreachable, alive, competent (false alarm) | root proves liveness with a fresh signature; determination withdrawn | 1 step |

## 3. Invariants the custody layer must uphold

1. No single actor (including the root) can destroy reconstruction ability.
2. No custodian can reconstruct alone below the threshold.
3. Every shard-loss event leaves a margin (K < N - 1 at all times; lost
   shards are re-shared proactively).
4. Duress presentation is indistinguishable from key presentation to any
   attacker who lacks the registry's alarm commitments.
5. Custody state changes (re-sharding, custodian replacement) require the
   same legality-gate discipline as succession itself while the root is
   silent.

## 4. What custody cannot mitigation

- Fraud committed by the root while alive and competent.
- A custodian coalition at or above the threshold acting BEFORE the alarm
  machinery exists (genesis moment is the risk; mitigate with witnessing).
- Physical seizure of a threshold number of shards from geographically
  diverse custodians in a short window -- costly, but a state-scale
  adversary can try; diversity is the mitigation, not a guarantee.

## 5. Interface to the rest of the protocol

- The registry stores shard *commitments* and ceremony transcripts, never
  shards.
- The dead-man trigger is the only component that talks to the legal layer
  unprompted; its determinations enter through the standard legality gate.
- The succession engine consumes custody only through two predicates:
  `preimage_ok(successor)` and `reconstruction_ready()`. Both are
  necessary for activation; neither is sufficient without the legality
  gate.
