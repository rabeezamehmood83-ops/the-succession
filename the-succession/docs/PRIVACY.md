# Privacy & Data Minimization

## The load-bearing rule

**Registers hold rules, not persons.** The gray-area register (`registry/gray_areas.json`),
the mitigation framework (`register/judicial-mitigations.json`), the specs, and the implementation
contain zero personal data — by design, not by accident. This is load-bearing because the
project's legitimacy strategy requires *publicity*: the corpus must remain publicly
checkable by a stranger with a laptop and Python (the ₨0 law, docs/06). Publicity plus
PII equals harm; therefore PII is excluded at the door.

## Rules

1. **No PII in the corpus.** Gray areas, mitigations, specs, and attack records are
   abstractions. A real case may *inspire* an entry (CONTRIBUTING.md section 1 requires
   "real-world friction"); the entry records the structure of the dilemma, never the
   parties. Pseudonymized case studies, if ever added, get a separate opt-in corpus —
   never merged into the register.
2. **Ceremony material is never digitized.** Shards, instrument drafts, and witness
   records live on paper ([`RECOVERY.md`](RECOVERY.md)). Nothing that grants authority is
   emailed, committed, or photographed. This is also a ₨0 rule: paper is free, and free
   storage that never existed cannot leak.
3. **The register is a taxonomy, not a case database.** Individuals executing their own
   successions do so with private instruments and private records; this project publishes
   the *rules*, not the *cases*. The failure scenarios in `docs/03-failure-scenarios.md`
   are composite fictions with real friction patterns — no real persons.
4. **The ledger hashes canonical files, not people.** `ledger/genesis.json` covers corpus
   paths only; no maintainer or contributor identity data is part of the chain.

## Honest conflicts

- **Right-to-be-forgotten vs. append-only registers.** The register's IDs are stable and
  never renumbered (GA-20 answers silent edits; the ledger makes tampering detectable).
  Resolution: the corpus never contains personal data, so there is nothing to erase. The
  conflict is real only for *event* records, which this project deliberately does not
  operate.
- **Publicity vs. tactical privacy.** An in-progress succession benefits from privacy;
  the corpus's legitimacy benefits from publicity. Resolution: instruments and events are
  private, rules are public. The project never hosts instruments or ceremonies — the
  runbook ([`OPERATIONS.md`](OPERATIONS.md)) is procedure, not service.

## If this project ever handles PII (declared boundary)

It does not, and any proposal that would make it do so is rejected by policy: the moment
the corpus holds PII it inherits data-protection obligations across jurisdictions that
cannot be met under the ₨0 law — the privacy rule and the budget law are the same rule.
