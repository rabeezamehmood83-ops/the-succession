# Governance of The Succession

A protocol about succession that has no succession plan for itself is a fraud.
This document applies the project's own principles to the project.

## 1. Who governs

Governance is held by the **Succession Working Group** — at genesis, the
founding maintainer(s). The working group is not an institution; it is a set of
capacities (merge rights, ledger anchor, citation authority) that must remain
transferable at all times. Per the re-anchoring discipline (M-14) applied to
ourselves, the protocol's legitimacy must not die with its stewards.

## 2. Amendment procedure (pinned, time-locked, logged)

Changes to this corpus follow the same shape the protocol prescribes for
amending a succession constitution — pinned, time-locked, logged:

1. **Proposal** — a pull request describing the change and which register
   entries (GA-xx) or mitigations (F-xx) it touches.
2. **Challenge window (M-03 analog)** — the proposal stays open for at least
   **14 days** before merge. Any raised objection must be answered in-thread or
   the window restarts.
3. **Supermajority** — for changes to the charter (`docs/00`), the register
   schema, or this document: assent of a supermajority of active maintainers,
   where "active" means a commit, review, or comment in the previous 180 days.
4. **Ledger re-anchoring** — the merge commit regenerates `ledger/genesis.json`,
   so the constitution's hash chain visibly moves.

## 3. Maintainer succession (the protocol applied to itself)

The **Liveness/Life Gap** applies to maintainership: a maintainer's *liveness*
(activity) is observable, but their *loss of capacity or intent* is a judgment,
not a signal. Therefore maintainership transfers by **ruling, not silence**:

- If no active maintainer has acted for **180 days**, any contributor may open
  a pull request titled `Succession Claim: <handle>` proposing new maintainers.
- The claim stays open **90 days** (challenge window).
- If unchallenged for the full window, it merges and the working group's
  capacities transfer.
- If challenged, the dispute is resolved by the amendment supermajority of the
  last active cohort; if that cohort is unreachable, the longest unbroken chain
  of merged corpus history decides — continuity over claimancy.

This mirrors the protocol's core design law: **signals never execute; only a
ruling executes** — here, the merged succession claim is the ruling.

## 4. Disputes

Technical disputes (spec, validator, schema) are settled by the linter and by
TLC, not by argument: if `make check` is green, the corpus is consistent;
consistency is necessary but not sufficient, and the challenge window is where
sufficiency gets argued.

Substantive disputes (theorem scope, register entry acceptance) follow the
amendment procedure. The project does not adjudicate external events; it only
maintains the corpus.

## 5. What governance refuses to do

- It does not accept paid placements, sponsored register entries, or mitigations
  without stated residual risk.
- It does not grant any single party a permanent override — including itself.
  The amendment procedure is the only path, and it is time-locked.
- It does not declare the protocol "finished." A succession protocol that
  cannot be amended is GA-11 (The Regress) with better fonts.

## 6. Integrity anchor

`ledger/genesis.json` is the corpus's self-hash. Anyone with Python 3 and no
internet connection can verify the corpus has not been silently altered:

```bash
python3 scripts/succession_ledger.py verify
```

This is the smallest honest demonstration of the project's thesis: verification
can be permissionless and free, but *authority over what the verification
means* still needs a court.
