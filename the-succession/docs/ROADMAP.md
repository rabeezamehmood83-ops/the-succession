# ROADMAP - the ₨0 execution path

Everything below runs on free tooling. Budget required: zero.

## Track A - theory (publish the idea)

| Milestone | Deliverable | Cost | Status |
|-----------|-------------|------|--------|
| A0 | Founding document + whitepaper draft | free | done (`README.md`, `docs/WHITEPAPER.md`) |
| A1 | Gray Area Register (22 entries, honest statuses) | free | done (`registry/`) |
| A2 | Reconcile GA-12..GA-22 against original register notes | free | **open - yours** |
| A3 | Theorem 1 writeup, journal/standalone form | free | partial (whitepaper §4) |
| A4 | Public repo (GitHub free tier) + GitHub Pages mirror of docs | free | open |
| A5 | arXiv preprint (cs.CR) | free | open |
| A6 | Outreach: targeted emails to estate-law / AI-governance researchers | free | open |

## Track B - engineering (prove it runs)

| Milestone | Deliverable | Cost | Status |
|-----------|-------------|------|--------|
| B0 | Zero-dependency reference implementation + 44 tests | free | done (`succession/`, `tests/`) |
| B1 | Adversarial scorecard: 22 attacks, none exploited | free | done (`succession/attacks.py`) |
| B2 | TLA+ specs, model-checked with TLC | free | done (`specs/` - 2 pass, 1 falsifies by design) |
| B3 | Judicial contracts, testnet-only | free | done (`contracts/` - unaudited) |
| B4 | Contract tests (Foundry) + local Anvil deployment demo | free | open |
| B5 | End-to-end "personal-scale" demo: estate custody succession with a court ruling in the loop | free | open |
| B6 | Security review pass + honest threat-model update | free | open |

## The ₨0 toolchain

| Need | Free tool |
|------|-----------|
| Code hosting + CI | GitHub + GitHub Actions (free tier) |
| Docs site | GitHub Pages / mkdocs (free) |
| Model checking | OpenJDK + tla2tools.jar (free) |
| Contracts build/test | Foundry (free) or Remix IDE (browser, free) |
| Chain to test on | Anvil (local) or Sepolia via public faucets |
| Preprint | arXiv (free) |
| Discussion | GitHub Issues (free) |

## Suggested 90-day sequence

1. **Weeks 1-2** - reconcile the register (A2); tag ; push to GitHub
   (A4). The repo already passes its own CI.
2. **Weeks 3-6** - Foundry tests for the contracts (B4); deploy the four
   contracts to Anvil and then Sepolia (free faucets only).
3. **Weeks 7-10** - personal-scale demo (B5): the estate-custody scenario
   where estate law meets automated keys - the theorem's real-world anchor.
4. **Weeks 11-13** - whitepaper incorporating the demo; arXiv
   preprint (A5); first outreach wave (A6).

## What would make 

- More gray areas (the register is designed to grow; IDs are stable).
- A second TLA+ spec modeling the full DISPUTED cycle.
- Contract tests that replay the 22 attacks against the Solidity layer.
- An explicit personal-scale protocol profile (custody of one life's
  digital estate) - small enough to test, sharp enough to publish.
