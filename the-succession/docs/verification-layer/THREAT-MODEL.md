# Threat Model

November 2026

## Assets under protection

1. **Sovereignty** -- the uniqueness of the active trust root (never two).
2. **Legitimacy** -- the chain of lawful authorization from the old root to
   the new one.
3. **Availability** -- the estate's usability during and after the
   transition (bounded vacancy; no permanent freeze).
4. **Destination integrity** -- assets reach the designated successor,
   minus pre-committed claims (reserves), never clawed back after transfer.
5. **Privacy** -- the protocol itself discloses no estate size, relations,
   or ruling content.

## Adversary classes

| Class | Example | Budget | Primary targets |
| --- | --- | --- | --- |
| Grief-freezer | anonymous disputer, relitigant | low | availability, finality |
| Forum shopper | successor or heir picking a friendly court | medium | legitimacy |
| Colluder | bribed oracle quorum | medium | legitimacy, sovereignty |
| Coercer | kidnapper, extortionist, abuser | medium | destination, privacy |
| Impostor | wrong legal person with right key | medium | sovereignty, legitimacy |
| Time bandit | exploit of ordering windows | medium | sovereignty |
| Creditor/tax authority | post-transfer claims | high (legal) | destination |
| State actor | compelled oracles, sanctions, capture | state-level | all |

## Entry points and defenses (mapped to mitigations)

| Entry point | Defense | Residual |
| --- | --- | --- |
| Junk dispute freezes estate | M-01 bond, M-07 escalation ladder | wealthy griefers can post bonds |
| Friendly-forum ruling | M-02 forum pre-commitment | capture of the pre-committed forum |
| Fabricated legal event | M-05 staking/slashing, M-06 diversity | state compulsion of oracles (GA-10, declared) |
| Emergency-lane abuse | M-04 dual key + post-hoc review, rollback to escrow | council+quorum collusion |
| Coerced keyholder | M-08 duress keys, alarm-freeze | physical violence beyond alarm design |
| Impostor satisfies preimage | M-10 key+legal-person binding | document-standardization gaps |
| Revoke/activate race | M-09 total ordering (revoke wins) | none known |
| Oracle-set change mid-dispute | M-03 commit-reveal + snapshot | post-reveal coordination |
| Parallel registry | M-11 canonical registry | social fork persists outside protocol |
| Post-transfer claims | M-12 trusteeship, M-13 reserve escrow | undersized reserves |
| Sanctioned successor | M-14 gate + escrow (reversible) | multi-list politics |
| Endless relitigation | M-15 finality attestation | states rejecting the attestation |
| Key loss / destroyed root | M-08 sharded ceremony, dead-man trigger | custodian collusion above threshold |

## What the protocol explicitly does NOT defend

1. **Fraud during the root's life.** QuadrigaCX's clients lost most funds to
   Cotten's fraud (per the Ontario Securities Commission), not to the
   succession event. Custody design (M-08) narrows the window; it cannot
   police a living root's misconduct.
2. **Physical-world attacks on custodians and heirs** beyond the alarm and
   privacy mechanics.
3. **A state that rejects the protocol's legitimacy entirely.** M-06
   diversity and M-02 pre-commitment raise the cost; GA-10 is declared
   residual: mitigated, never eliminated.
4. **Protocol-level code bugs in a future Track B implementation.** This
   repository validates the design (model checking + fault injection), not
   a deployment. Deployed code will need audits this repository cannot
   substitute.

## Trust assumptions

- A majority of the diverse legal-oracle set is honest OR wronged rulings
  are detectable and slashable in the pre-committed forum.
- The canonical registry's host infrastructure (chain or notarized state
  root) is available; if destroyed, the re-genesis covenant in
  `GOVERNANCE.md` applies.
- At least `threshold` custody shards remain recoverable (3-of-5 default).
- Law in the pre-committed forum recognizes the procedural wrappers
  (trusteeship, escrow, attestation evidence).

## STRIDE mapping (condensed)

- **Spoofing** -> impostor successor (M-10), forged rulings (M-03
  commitments, M-05 slashing).
- **Tampering** -> registry fork (M-11), ruling tampering (commit-reveal).
- **Repudiation** -> attested finality (M-15), ceremony logs (KEY-CUSTODY).
- **Information disclosure** -> commit-reveal + ZK entitlement (M-03, M-11).
- **Denial of service** -> grief disputes (M-01, M-07), freezes (M-08
  shards, M-09 ordering).
- **Elevation of privilege** -> emergency lane (M-04), rogue registry (M-11
  canonicality).
