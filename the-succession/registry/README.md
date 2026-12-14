# Registry -- the Gray Area Register (protocol state)

This directory holds the register as **protocol state**, not documentation.

## Files

- `gray_areas.json` -- the canonical register: 22 gray areas
  (`GA-01`..`GA-22`), each with class, defense status, defense
  mechanism, implementation module, and test reference.

## Why this is protocol state

The engine pins the register's SHA-256 digest at arming time
(`GrayAreaRegister.digest_of()`); any mutation between arming and effect
blocks the succession (GA-20, Capture of the Register). The register
applies to itself: silently editing this file is exactly the attack the
register exists to name.

## Schema (gray_areas.json)

| Field | Meaning |
|---|---|
| `version`, `updated`, `provenance_note` | corpus metadata |
| `areas[].id` | `GA-NN`, stable, never reused; new entries append |
| `areas[].title` | short canonical name |
| `areas[].class` | `jurisdiction` \| `statute` \| `legitimacy` \| `capture` \| `integrity` \| `power` \| `foundational` |
| `areas[].summary` | the divergence, in plain text |
| `areas[].defense.status` | `BLOCKED` (a guard + test enforce it) \| `MITIGATED` (contained, not closed) \| `OPEN` (acknowledged unsolved) |
| `areas[].defense.mechanism` | the concrete guard |
| `areas[].defense.module` | where the guard lives (must exist; CI checks) |
| `areas[].defense.test` | where the guard's test lives |
| `areas[].provenance` | `confirmed` (founding discussion) \| `reconstructed` (rebuilt while implementing; reconcile against original notes) |

## Tooling

- `scripts/validate_register.py` -- schema, statuses, contiguity
- `tools/gen_register_doc.py` -- regenerates `docs/GRAY_AREA_REGISTER.md`
  from this file (NFR-5: the markdown is a generated view; never edit it
  by hand)
- `make check` / `make register-doc`

## Acceptance bar for new entries

See [CONTRIBUTING.md](../CONTRIBUTING.md): a concrete decision or event,
real-world friction, not dissolvable by rephrasing, an honest defense
status (OPEN is respectable; false BLOCKED is not).
