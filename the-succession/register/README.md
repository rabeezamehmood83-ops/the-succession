# Register -- the judicial mitigations framework (M-01..M-15)

The gray-area register lives in [registry/](../registry/) as protocol
state. This directory holds the companion **mitigation framework**: the
fifteen mitigations, deduplicated from the register's defense mechanisms and
mapped onto the five pillars of the judicial architecture.

## Files

- `judicial-mitigations.json` -- 4 pillars + the integration pillar
  (`P-I`..`P-V`) and 15 mitigations (`M-01`..`M-15`), each with a mechanism
  precise enough to mock up, the gray areas it addresses, and a
  **mandatory residual risk** statement.

## Schema (judicial-mitigations.json)

| Field | Meaning |
|---|---|
| `pillars[].id` | `P-I` Standing Registry · `P-II` Ruling Oracle · `P-III` Adversarial Court Process · `P-IV` Emergency Veto with Sunset · `P-V` SuccessionRegistry (integration) |
| `mitigations[].id` | `F-NN`, stable, never reused |
| `mitigations[].pillar` | primary pillar enforcing the mechanism |
| `mitigations[].mechanism` | precise enough to mock up |
| `mitigations[].addresses` | gray-area IDs (must exist in `registry/gray_areas.json`) |
| `mitigations[].residual_risk` | what the mitigation does **not** solve -- mandatory; mitigations without stated residual risk are rejected as marketing |

## Invariants enforced by tooling

`scripts/validate_register.py` (run via `make check`) enforces: schema
conformance, sequential ids, real cross-references, and **total
coverage** -- every gray area has >= 1 mitigation, every mitigation addresses >= 1
gray area. `scripts/judicial_mapper.py` renders the matrix.
