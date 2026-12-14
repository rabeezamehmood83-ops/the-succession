# 04 — The Judicial Architecture

**Track A · 2026-11-09 · CC-BY-4.0**

Four pillars carry the on-chain/off-chain split that makes rulings
consumable by cryptography without letting code synthesize legitimacy:

> **The chain gives rulings integrity and memory. Courts keep
> legitimacy.**

## Pillar I — The Standing Registry

*Who may challenge?* (GA-01; supports GA-18)

Standing is granted, audited, revocable — never assumed. Challenges
from unregistered parties cannot be filed; a positive bond deters
vexatious filings while keeping the door genuinely open to
public-interest fiduciaries.

- Code: `succession/judicial.py::StandingRegistry`
- Contract: `contracts/src/StandingRegistry.sol`
- Mitigations: M-01 (Standing Registry & Bond)

## Pillar II — The Ruling Oracle

*What is the lawful life-status?* (GA-13, GA-14; supports GA-03, GA-12,
GA-16)

The only lawful source of life-status. Registered courts issue signed,
immutable rulings; conflicting or reversing rulings require a panel of
at least three judges. There is no constructor from signals anywhere in
the system — Theorem 1 is a type-level fact here, not a policy hope.

- Code: `succession/life.py::RulingOracle`, `succession/liveness.py`
- Contract: `contracts/src/LifeRulingOracle.sol`
- Mitigations: M-03 (Bounded Human Warrants), M-04 (Comprehension
  Attestation), M-10 (Registered-Court Anchoring), M-11 (Ruling-Only
  Effect), M-12 (Plurality Requirement, panel half)

## Pillar III — The Adversarial Court Process

*How is a challenge decided?* (GA-01, GA-02, GA-18, GA-21; supports
GA-09, GA-22)

Challenges are filed in one pinned venue (no forum shopping), with
bonds, multi-source evidence, and a panel of distinct judges. The
structural separation of powers is enforced: the quorum selector is not
the successor; judges are independent of both.

Pillar III is deliberately NOT a contract: argument quality, evidence
weight and judicial reasoning are off-chain facts. The chain pins their
outcomes, not their content.

- Code: `succession/judicial.py::AdversarialCourt`
- Mitigations: M-02 (Jurisdiction Registry), M-06 (Structural Separation),
  M-12 (Plurality Requirement, evidence half), M-15 (Reliance Ledger)

## Pillar IV — The Emergency Veto with Sunset

*What about emergencies?* (GA-09, GA-10; supports GA-14)

Emergency powers exist but are leash-bound: expiry is mandatory at
invocation, the horizon is capped, the veto voids itself on sunset,
ordinary effect is suspended while it stands, and an unreviewed seizure
auto-reverts. Every invocation is in the log and the history.

- Code: `succession/judicial.py::EmergencyVeto`
- Contract: `contracts/src/EmergencyVeto.sol`
- Mitigations: M-09 (Sunset Enforcement)

## (Integration) — The SuccessionRegistry

*What binds the pillars together?* (GA-08, GA-20; supports GA-05, GA-15,
GA-17, GA-19)

One hash-chained log; arming-time pinning of the quorum root, the
succession-key commitment, the register digest and the legal baseline;
schism alarms on double effect and duplicate seats; decline handling;
re-anchoring discipline.

- Code: `succession/succession.py`, `succession/quorum.py`,
  `succession/log.py`, `succession/registry.py`
- Contract: `contracts/src/SuccessionRegistry.sol`
- Mitigations: M-05 (Decline Transition), M-07 (Epoch Pinning), M-08 (Schism
  Alarm), M-13 (Symmetric Capacity Re-attestation), M-14 (Re-anchoring
  Rule)

## The fifteen mitigations

| ID | Mitigation | Pillar | Residual risk (one line) |
|---|---|---|---|
| M-01 | Standing Registry & Bond | I | The registry is itself a capture target (GA-20) |
| M-02 | Jurisdiction Registry | III | The recognized set is a political artifact |
| M-03 | Bounded Human Warrants | II | Must track external law (doctrine drift, GA-17) |
| M-04 | Comprehension Attestation | II | Signature measures restatement, not understanding |
| M-05 | Decline Transition | V | Timed refusals can still be strategic |
| M-06 | Structural Separation | III | Compliant agents can be planted early |
| M-07 | Epoch Pinning | V | Protects state, not the world outside it |
| M-08 | Schism Alarm | V | Detects schism; does not adjudicate it |
| M-09 | Sunset Enforcement | IV | The provisional window is itself dangerous |
| M-10 | Registered-Court Anchoring | II | Open: the regress is managed, not answered |
| M-11 | Ruling-Only Effect | II | Concentrates trust in the oracle (see M-10/M-12) |
| M-12 | Plurality Requirement | II | Correlated capture of a whole panel defeats it |
| M-13 | Symmetric Re-attestation | V | Intervals are judgment calls |
| M-14 | Re-anchoring Rule | V | Total collapse has no in-protocol answer |
| M-15 | Reliance Ledger | III | Compensation pricing has no protocol answer |

Full machine-readable form: `register/judicial-mitigations.json`. Coverage
against all 22 gray areas is enforced by `scripts/validate_register.py`
and rendered by `scripts/judicial_mapper.py` — no gray area may sit
unmapped, no mitigation may sit unused.

## Pillar-to-gray-area coverage

| Pillar | Directly defends | Supports |
|---|---|---|
| I Standing | GA-01 | GA-18 |
| II Rulings | GA-13, GA-14 | GA-03, GA-12, GA-16 |
| III Adversarial process | GA-01, GA-02, GA-18, GA-21 | GA-09, GA-22 |
| IV Emergency sunset | GA-09, GA-10 | GA-14 |
| (integration) SuccessionRegistry | GA-08, GA-20 | GA-05, GA-15, GA-17, GA-19 |

The foundational gray areas — GA-11 (regress), GA-17 (doctrine drift),
GA-19 (orphaned epoch), GA-22 (reversion contention) — are honest about
their limits: mitigated or open, never claimed blocked. See
`docs/GRAY_AREA_REGISTER.md` (generated from `registry/gray_areas.json`).

## Honest limits

- **Oracles.** Death, capacity, revival are off-chain facts; the court
  still trusts attesting institutions it cannot cryptographically verify
  (GA-21). The architecture narrows the trust to *specific, named,
  reviewable* attesters, requires two independent sources, and never
  lets an attester execute.
- **State recognition.** A chain-recorded ruling is not automatically a
  lawful ruling in any jurisdiction (GA-16). Track A's model-statute
  work exists to close this; until it closes, the architecture is
  lawful *in form* and contestable *in fact* — which is still strictly
  better than the default.
- **Capture.** Judges can be captured (GA-18), quorums can erode
  (GA-06), registers can be rewritten (GA-20). The mitigations price these
  attacks and surface them as *events* — visible, challengeable, priced
  — rather than preventing them absolutely. Prevention absolute is
  trust absolute; the architecture refuses the trade.

## Design rule

If a mechanism would require the chain to *decide* something — fitness,
personhood, fairness, truth — it belongs to a court. The protocol's job
is to make the court's decision consumable, contestable, and impossible
to forge — and to make sure that when institutions fail, the failure is
visible in the log rather than invisible in the design.
