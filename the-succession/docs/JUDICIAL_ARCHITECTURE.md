# The Judicial Architecture

Four pillars carry the on-chain/off-chain split that makes rulings
consumable by cryptography without letting code synthesize legitimacy:

> **The chain gives rulings integrity and memory. Courts keep legitimacy.**

## Pillar I - Standing Registry

*Who may challenge?* (GA-01)

Standing is granted, audited, revocable - never assumed. Challenges from
unregistered parties cannot be filed; a positive bond deters vexatious
filings while keeping the door genuinely open to public-interest
fiduciaries.

- Code: `succession/judicial.py::StandingRegistry`
- Contract: `contracts/src/StandingRegistry.sol`

## Pillar II - Ruling Oracle

*What is the lawful life-status?* (GA-13, GA-14)

The only lawful source of life-status. Registered courts issue signed,
immutable rulings; conflicting or reversing rulings require a panel of at
least three judges. There is no constructor from signals anywhere in the
system - Theorem 1 is a type-level fact here, not a policy hope.

- Code: `succession/life.py::RulingOracle`
- Contract: `contracts/src/LifeRulingOracle.sol`

## Pillar III - Adversarial Court Process

*How is a challenge decided?* (GA-01, GA-02, GA-18, GA-21)

Challenges are filed in one pinned venue (no forum shopping), with bonds,
multi-source evidence, and a panel of distinct judges. The structural
separation of powers is enforced: the quorum selector is not the successor;
judges are independent of both.

Pillar III is deliberately NOT a contract: argument quality, evidence
weight and judicial reasoning are off-chain facts. The chain pins their
outcomes, not their content.

- Code: `succession/judicial.py::AdversarialCourt`

## Pillar IV - Emergency Veto with Sunset

*What about emergencies?* (GA-09, GA-10)

Emergency powers exist but are leash-bound: expiry is mandatory at
invocation, the horizon is capped, the veto voids itself on sunset, ordinary
effect is suspended while it stands, and an unreviewed seizure auto-reverts.
Every invocation is in the log and the history.

- Code: `succession/judicial.py::EmergencyVeto`
- Contract: `contracts/src/EmergencyVeto.sol`

## Pillar-to-gray-area coverage

| Pillar | Directly defends | Supports |
|--------|------------------|----------|
| I Standing | GA-01 | GA-18 |
| II Rulings | GA-13, GA-14 | GA-03, GA-12, GA-16 |
| III Adversarial process | GA-01, GA-02, GA-18, GA-21 | GA-09, GA-22 |
| IV Emergency sunset | GA-09, GA-10 | GA-14 |
| (integration) SuccessionRegistry | GA-08, GA-20 | GA-05, GA-15, GA-17, GA-19 |

The three foundational gray areas - GA-11 (regress), GA-17 (doctrine
drift), GA-19 (orphaned epoch), GA-22 (reversion contention) - are honest
about their limits: mitigated or open, never claimed blocked. See
`docs/GRAY_AREA_REGISTER.md`.

## Design rule

If a mechanism would require the chain to *decide* something - fitness,
personhood, fairness, truth - it belongs to a court. The protocol's job is
to make the court's decision consumable, contestable, and impossible to
forge - and to make sure that when institutions fail, the failure is
visible in the log rather than invisible in the design.
