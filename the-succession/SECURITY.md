# Security Policy

## Scope

This repository contains protocol design artifacts, formal specifications,
model checkers, and a fault-injection verification harness. There is no
deployed code, no live system, and no key material in this repository.

## Reporting

- Design flaws (attacks on the protocol as specified): open an issue titled
  `[DESIGN] <summary>` referencing the gray-area IDs (GA-xx) and mitigations
  (F-xx) involved.
- Model/harness bugs (wrong invariants, non-reproducible runs): open an
  issue titled `[MODEL] <summary>` with the seed and command line.
- Neither channel handles real-world security incidents, because there is
  no real-world deployment to have them.

## Reproducibility statement

Every number in `report/` is regenerable with:

```bash
python3 run_tests.py
```

Runs are seeded; identical inputs produce identical outputs. If a run of
the same commit produces different numbers, that is a bug worth reporting
under `[MODEL]`.

## What we will not accept

- Reports that a model is "only a model" -- the limitations section of
  `report/test-report.md` and the honesty notes in the register already
  declare scope. Reports that sharpen a specific gap (a failure class the
  pathogens miss, an invariant that should exist) are gold; keep those
  coming.
