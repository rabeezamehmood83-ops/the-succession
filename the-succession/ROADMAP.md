# ROADMAP — The Succession

**2026-11-10 · ₨0 throughout (law: docs/06)**

Track A = theory & law · Track B = engineering & formal methods.
Milestone statuses are honest: `done` means it exists in this corpus and
runs; `open` means it does not exist yet.

---

## Track A — theory (publish the idea)

| Milestone | Deliverable | Cost | Status |
|-----------|-------------|------|--------|
| A0 | Founding document + whitepaper draft | free | done (`README.md`, `docs/WHITEPAPER.md`) |
| A1 | Gray Area Register (22 entries, honest statuses) | free | done (`registry/gray_areas.json`, generated `docs/GRAY_AREA_REGISTER.md`) |
| A2 | Reconcile GA-12..GA-22 against original register notes | free | done — reconciled in the genesis corpus; `provenance: reconstructed` retained until an original-note holder signs off |
| A3 | Theorem 1 writeup, journal/standalone form | free | partial (`docs/02-liveness-life-gap.md`, whitepaper §4) |
| A4 | Public repo (GitHub free tier) + GitHub Pages mirror of docs | free | open |
| A5 | arXiv preprint (cs.CR) | free | open |
| A6 | Outreach: estate-law / AI-governance researchers | free | open |

## Track B — engineering (prove it runs)

| Milestone | Deliverable | Cost | Status |
|-----------|-------------|------|--------|
| B0 | Zero-dependency reference implementation + test suite | free | done (`succession/`, `tests/` — 48 tests green) |
| B1 | Adversarial scorecard: 22 attacks, none exploited | free | done (`succession/attacks.py` — 18 BLOCKED / 3 MITIGATED / 1 OPEN / 0 EXPLOITED) |
| B1.5 | **Real-data campaign: 25 cited incidents × 20 seeds = 500 runs** | free | **done** — `tools/realdata_harness.py`: 500/500 pass, 8,117 assertions, 857/857 injections blocked, all 22 gray areas exercised (`docs/REAL-DATA-REPORT.md`); CI slice in `tests/test_real_data.py` |
| B2 | TLA+ specs, aligned and linted; TLC model-checked | free | **done** — all four module/config pairs parse and check (`specs/RESULTS.md`): `Succession` clean (825 states), `Quorum` clean (18,015 states), `succession` clean (default + 3-judge models), `LivenessGap` violates `SilenceImpliesDeath` **by construction** — the theorem, demonstrated |
| B3 | Judicial contracts, testnet-only | free | done as source (`contracts/` — unaudited, not compiled in CI) |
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

## 90-day sequence

1. **Weeks 1–2** — tag ; push to GitHub (A4). TLC evidence archived
   (`specs/RESULTS.md`); B2 closed. The repo already passes its own CI.
2. **Weeks 3–6** — Foundry tests for the contracts (B4); deploy the four
   contracts to Anvil and then Sepolia (free faucets only).
3. **Weeks 7–10** — personal-scale demo (B5): the estate-custody
   scenario where estate law meets automated keys — the theorem's
   real-world anchor, replaying S1–S5 (`docs/03`) through the engine.
4. **Weeks 11–13** — whitepaper incorporating the demo; arXiv
   preprint (A5); first outreach wave (A6).

## What would make 

- More real incidents in the campaign corpus (the harness takes any
  incident entry; post-2025 incidents slot in as they occur).
- More gray areas (the register is designed to grow; IDs are stable).
- Deeper TLA+ models: adversarial judges, two-register schism, real deadlines
  (see `specs/README.md`, "not modeled yet").
- Contract tests that replay the 22 attacks against the Solidity layer.
- An explicit personal-scale protocol profile (custody of one life's
  digital estate) — small enough to test, sharp enough to publish.

## Standing constraints (all phases)

1. **₨0** — no paid dependency anywhere in the build/verify path.
2. **Counterexamples over consensus** — a broken guard is a finding; mitigation
   the guard *and* the register.
3. **No standing overrides** — nothing merges that grants any party
   (including the working group) a permanent bypass of the amendment
   window.
