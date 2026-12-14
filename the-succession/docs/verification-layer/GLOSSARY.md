# Glossary

- **Trust root** -- the entity (human, institution, or machine) whose word
  is final for a given rule-set; the thing that succeeds.
- **Succession** -- the lawful, secure transfer of trust-root status from a
  predecessor to a successor.
- **Legality gate** -- the composition rule: activation requires both a
  confirmed legal event (diverse quorum) and cryptographic preimage
  evidence. Neither alone activates anything.
- **Legal event** -- a court-recognized determination (death, incapacity)
  that opens the succession window.
- **Legal oracle** -- an attestation service authorized to relay a forum's
  determinations into the protocol; staked (M-05), diverse (M-06).
- **Vacancy** -- the interval with no active root. Bounded (BoundedVacancy)
  from legal confirmation; bounded BELOW by the legal layer's latency.
- **Liveness/Life Gap theorem** -- liveness is cryptographic; life is
  legal. The protocol bounds its reaction, never the determination of
  death itself.
- **Gray area** -- a registered scenario where two legitimate orders (legal
  vs cryptographic, or two legal orders) give conflicting answers. The
  register holds 22.
- **Mitigation** -- one of 15 mechanisms (M-01..M-15) in 4 pillars that blocks,
  delays, prices, hides, or reorders a registered failure mode.
- **Failure class** -- the mechanism-level family of a gray area (SCHISM,
  VACANCY, COLLUSION, ...), the unit the fault-injection harness injects.
- **Full stack** -- all 15 mitigations active simultaneously; the protocol's
  recommended configuration.
- **Finality attestation** -- the protocol's res judicata: a binding record
  that a resolved dispute cannot be reopened against the canonical registry.
- **Canonical registry** -- the single succession registry whose word is
  authoritative; any fork is by definition not the registry.
- **Duress key** -- a key that authenticates like the real key but triggers
  an alarm-freeze instead of execution.
- **Dead-man trigger** -- a silence-activated pre-filing of the legal
  determination; starts the legal clock early.
- **Reserve escrow (M-13)** -- pre-committed liquidity that absorbs
  heirship, elective-share, and tax claims so principal is never clawed
  back.
- **Sanctions gate (M-14)** -- screens the successor at the door; routes to
  reversible escrow, never confiscation.
- **Fault-injection harness** -- this repository's verification method:
  inject a registered failure class, apply a mitigation variant, assert the
  invariant outcome. Seeded and reproducible.
- **Real-data calibration** -- scenario parameters taken from documented
  public cases (amounts, delays, jurisdictions, outcomes) rather than
  invented; the first 3 of 6 seed slots per variant use exact values.
