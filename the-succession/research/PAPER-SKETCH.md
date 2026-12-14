# Paper Sketch — The Liveness/Life Gap

Track A · target: security or law-and-technology venue

---

## Working title

**"Liveness Is Cryptographic, Life Is Legal: The Verification Gap in Cryptographic
Succession Protocols"**

(Alt: *"Death Is Not a Timeout: Adjudication as a Missing Primitive in Key Recovery
and Succession Systems"*)

## Abstract sketch (150 words)

Cryptographic systems increasingly make decisions that law reserves to courts: whether
an owner is alive, incapacitated, or competent; whether authority passed; who may act.
We formalize the resulting **Liveness/Life Gap**: any protocol that substitutes a signal
for a ruling on the life, death, or incapacity of a principal fails predictably —
wrongful succession on false positives, dead-hand strandings on false negatives — with
failures surfacing at maximal legal contention. We present the theorem, three corollaries,
and falsifiable predictions; evidence from inheritance-law friction, dead-hand smart
contracts, and social-recovery wallets; and The Succession, a succession protocol
architecture (register, on-chain judiciary, TLA+-checked invariants) that consumes legal
rulings rather than simulating them. We catalog 22 unresolved gray areas, 7 with no
known remedy. We argue the binding constraint on machine succession is not cryptography
but the machinery of legitimacy.

## Contributions (as a reviewer would count them)

1. A theorem with falsifiable predictions (P-A, P-B, P-C), grounded in three
   independently observable evidence classes.
2. A re-anchoring of legitimacy under verification asymmetry: from comprehension to
   contestable procedure.
3. An architecture (4 pillars) with machine-checked properties: no unratified transfer;
   emergency loans expire.
4. The first systematic register of gray areas (22) in cryptographic succession, with
   remedy coverage (15) and an explicit open frontier (7).

## Section outline

1. **Introduction** — the default coup; why succession is the maximal instance.
2. **The gap** — theorem, corollaries C1–C3, predictions P-A–P-C.
3. **Evidence** — case taxonomy from the three classes (each mapped to a prediction).
4. **The Succession** — pillars, mitigations M-01–M-15, the TLA+ results (including the
   deliberately failing `LivenessGap.tla` demonstration).
5. **The gray areas** — register digest; 18 blocked, 3 mitigated, 1 open (GA-11,
   the Regress) per the machine-checked coverage matrix.
6. **Related work** — per `RELATED-WORK.md`; the "adjacent, not equivalent" table.
7. **Discussion** — limits; what would falsify the theorem; ethics of designing for
   succession of authority generally.
8. **Conclusion** — the research agenda others can join.

## Suggested venues (all with zero-cost preprint paths)

- **IEEE S&P / USENIX Security / CCS** — systems-security framing, TLA+ as artifact.
- **Financial Cryptography (FC)** — dead-hand/smart-contract evidence class fits best.
- **Plus conference / law-and-tech journals** — legitimacy theory framing.
- Preprint: arXiv (cs.CR / cs.CY) — free, immediate, citable.

## Threats to validity (write this section honestly)

- Evidence classes are documented friction, not controlled experiments; predictions are
  correlational.
- The TLA+ model checks logic on small finite instances, not deployments.
- Jurisdiction variance: the bounded-warrants argument (M-03) is jurisdiction-dependent.
- Risk of overgeneralization: the theorem's scope is succession-like mechanisms, not all
  automation.

## Reproducibility package (part of this repository)

- `registry/gray_areas.json` (22 entries) + `register/judicial-mitigations.json` (15 mitigations)
  with validators (`scripts/validate_register.py`, `make check`).
- `specs/` — all four TLA+ modules + archived results (`specs/RESULTS.md`).
- `docs/03-failure-scenarios.md` (scenario methodology).
- `research/RELATED-WORK.md` (related-work table).
