# Governance and Upgrades

November 2026

## Who decides what

| Decision | Procedure | Threshold |
| --- | --- | --- |
| Parameter tuning (bond sizes, ladder length, window) | proposal + diverse-quorum ratification | diverse quorum + dispute window, attested |
| Oracle-set membership | staggered terms; replacement requires the same diversity rule (M-06) at all times | diverse quorum, no common supervisor |
| Mitigation upgrades (M-01..M-15 logic) | versioned spec change + model-check evidence (this repo's harness must pass against the new spec) | diverse quorum + public review window |
| Emergency pause of the judiciary | dual key (council + legal quorum), auto post-hoc review (M-04) | review can rollback to escrow |
| Canonical re-genesis (registry destroyed/captured) | covenant execution -- see below | pre-committed covenant conditions |

## The upgrade discipline

1. **No live-protocol self-modification.** The judiciary never rewrites its
   own rules mid-dispute; the oracle set is snapshotted per dispute (M-03),
   and parameter changes take effect only for disputes opened after the
   change is attested.
2. **Evidence gate for logic changes.** A mitigation upgrade must ship with: the
   updated TLA+ abstraction, a green run of this repository's harness
   (matrix + model check), and an updated `register/` entry for every gray
   area the change touches. No green harness, no upgrade.
3. **Declared residuals stay declared.** An upgrade may not silently
   promote GA-10 (state capture) to "solved"; if the claim changes, the
   register's `mitigations_sufficient_alone` must change and the report must
   show the new evidence.

## The re-genesis covenant (final backstop)

If the canonical registry's host infrastructure is destroyed, captured, or
permanently split, the protocol falls back to a pre-committed covenant
mitigated at genesis:

1. The last attested registry state root (published across independent
   channels at each attestation) is the seed.
2. Reconstruction requires the same diversity rules as an oracle quorum
   (M-06) plus the custody shard threshold (M-08).
3. The re-genesis event itself is a succession: it obeys the legality
   gate. The protocol eats its own dog food at the worst moment, on
   purpose.

## Governance gray areas (self-referential honesty)

The judiciary is itself a trust root and inherits the same disease it
treats. Governance capture maps onto the register:
- Parameter tuning abuse -> GA-02's logic (parameter shopping) -> mitigated
  by genesis pre-commitment and attested-change windows.
- Oracle membership capture -> GA-10 (declared residual).
- Upgrade-path abuse -> GA-22's logic (endless relitigation of rules) ->
  mitigated by the evidence gate and finality attestations of rule changes.
