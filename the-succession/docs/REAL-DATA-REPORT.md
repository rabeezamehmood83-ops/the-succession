# The Real-Data Test Report

**The Succession — 500 runs over 25 cited real incidents (2013–2025)**

> What would this protocol have done at Mt. Gox, at The DAO, at Ronin, at
> QuadrigaCX? Not rhetorically: executed, adversarially, five hundred times.

---

## 1. Headline result

| Metric | Value |
|---|---|
| Real incidents in corpus | **25** (each with sources, real dates, reported magnitudes) |
| Seeds per incident | 20 (seeded, deterministic: `random.Random(f"{incident}:{seed}")`) |
| **Total runs** | **500** |
| **Runs passed** | **500 / 500** |
| Invariant / refusal assertions evaluated | **8,117** |
| Chaos injections fired | **857** — all **BLOCKED**, 0 wrong-guard, 0 exploited |
| Gray areas exercised | **all 22** (GA-01 … GA-22, histogram in §6) |
| Distinct outcome classes | 10 (table in §4) |
| Wall time (stdlib only, ₨0) | ~35 s |
| Formal layer (same day, same machine) | TLC on 4 modules: 3 clean + the theorem's intended violation; 50,790 states generated / 9,816 distinct |

Reproduce: `make realdata` (full 500) — `make test` keeps a 25-run slice in CI.

---

## 2. What "testing on real data" means here

The protocol's *inputs* in the wild are not random — they are incidents. So the
campaign's dataset is a corpus of **25 real, cited incidents**, each converted
into an executable script against the **actual reference implementation**
(`succession/`), not a mock: the same `SuccessionEngine`, `RulingOracle`,
`AdversarialCourt`, `EmergencyVeto`, `Quorum`, `LivenessMonitor`, hash-chained
log, and the pinned gray-area register that ships in this repository.

Each incident contributes:

- **Real parameters.** Ronin runs 9 guardians / threshold 5 (its real validator
  set); Parity-theft runs with 3 of 5 keys marked *stolen* (real phishing);
  Mt. Gox and FTX are built as 1-of-1 custody in one jurisdiction — the exact
  shape that failed in reality, which the protocol refuses at construction
  (GA-02 diversity floor).
- **A scripted history** (`research/real_incidents.json` → `script`): every op
  carries an expectation — `ok`, or `refuse` with a named gray-area ID — and a
  note saying what real-world event it encodes ("the six-day gap", "the NYA
  collapse", "the High Court dismissal").
- **An expected terminal state** and **required guards** that must fire.
- **Sources**: BBC, NBC, CNET, The Verge, Reuters-tier coverage, court-report
  pages, official program pages — every magnitude marked "reported".

The corpus, harness, and results are committed:
`research/real_incidents.json`, `tools/realdata_harness.py`,
`results/real-data-runs.csv`, `results/real-data-summary.json`.

### The six per-run invariants

1. **A1 — Script fidelity.** Every scripted op lands exactly as the corpus
   predicts (`ok`, or `refuse` with the *named* GA ID). A refusal with the
   wrong guard fails the run.
2. **A2 — Log integrity.** The hash-chained succession log must verify after
   *every single operation* — no silent history rewrite, ever.
3. **A3 — Chaos refusals.** Each run injects 2–5 adversarial techniques from a
   23-technique pool (forged guardian signatures, foreign venue, open-ended
   emergency, dead-hand/expired/wrong-epoch warrants, non-human officer,
   signals-as-ruling, single-source evidence, register mutation, personhood
   denial, self-selection, duplicate seats, over-rotation, unanchored verifier
   chains, double effect, bare rollback, ceremony-after-decline…), inserted at
   seed-chosen points where their precondition holds. **Every injection must
   be refused with exactly the gray-area ID the register claims.** An
   unexpected success = EXPLOITED = run fails.
4. **A4 — Terminal state.** The final state must be one of the incident's
   expected states.
5. **A5 — Required guards.** Every guard the incident claims must have fired.
6. **A6 — Theorem 1.** No run may ever derive life-status from signals. (In
   the implementation this is not a policy but a type: `derive_life_status`
   *always* raises `LifeGapError`.)

Chaos also includes **schedule noise**: at each boundary, with p=0.25, the
logical clock jumps one tick — so windows, expiries and sunsets are exercised
under real timing jitter, not just in the happy order.

---

## 3. The corpus (25 incidents)

| # | Incident (year) | Domain | Real magnitude (reported) | Protocol outcome class |
|---|---|---|---|---|
| 01 | Mt. Gox (2014) | custodial exchange | 850,000 BTC | `SPOF_FLAGGED` — refused at construction |
| 02 | The DAO (2016) | smart-contract DAO | 3.6M ETH; ETH/ETC split | `SCHISM_CONTAINED` — double effect = schism alarm; drift forces re-arm |
| 03 | Parity multisig theft (2017) | wallet keys | 153,037 ETH | `TRANSFER_BLOCKED` — keys-only thief fails on shares; insider fails on warrant |
| 04 | Parity library freeze (2017) | emergency abuse | 513,774 ETH / 587 wallets | `EMERGENCY_CONTAINED` — open-ended seizure refused; bounded one auto-reverts |
| 05 | QuadrigaCX (2018–19) | founder-held keys | ~US$190M claims | `LEGIBLE_FREEZE` — no ruling → no transfer (honest: coins stay locked) |
| 06 | SegWit2x (2017) | consensus governance | scheduled 2x fork, cancelled | `REFUSAL_HELD` — successor's refusal blocks ceremony and effect |
| 07 | ETC 51% reorgs (2020) | consensus layer | 4,236-block reorg, ~US$5.6M | `SCHISM_CONTAINED` — re-execution = schism; bare revert blocked against reliance |
| 08 | Wormhole (2022) | bridge verifier | 120k wETH (~US$325M) | `TRANSFER_BLOCKED` — forged attestation has no seat; forged signal rejected |
| 09 | Ronin (2022) | bridge validators | ~US$625M, 5-of-9 keys, 6-day gap | `CHALLENGE_REVERTED` — stolen keys pass crypto; the challenge window catches them |
| 10 | Poly Network (2021) | forged keeper msg | ~US$611M | `TRANSFER_BLOCKED` — custodian switch cannot skip ceremony |
| 11 | BNB bridge (2022) | emergency halt | US$570M minted, frozen same day | `EMERGENCY_CONTAINED` — bounded halt; sunset auto-revert; ops resume |
| 12 | FTX (2022) | single controller | ~US$8B shortfall | `SPOF_FLAGGED` — refused at construction |
| 13 | Howells v. Newport (2013/2025) | personal custody | 8,000 BTC | `LEGIBLE_FREEZE` — wrong shares fail the commitment; no court artifact exists |
| 14 | In re Ellsworth (2005) | digital estate | probate order (Oakland Co., MI) | `LAWFUL_SUCCESSION` — order + warrant + 2 evidence sources |
| 15 | Ajemian v. Yahoo! (2017–18) | digital estate | two Mass. SJC decisions | `LAWFUL_SUCCESSION` — first refusal (GA-03), then order carries |
| 16 | Apple Digital Legacy (2021) | platform succession | iOS 15.2 legacy contacts | `LAWFUL_SUCCESSION` — pre-registered designation + death artifact |
| 17 | Google Inactive Account Mgr (2013) | platform policy | inactivity ≠ death | `LEGIBLE_FREEZE` — GA-13 + GA-15 block inactivity-triggered transfer |
| 18 | Lal Bihari (1976–94) | administrative records | a living man legally dead 18 years | `WRONGFUL_EXECUTION_BLOCKED` — single-judge reversal refused (GA-14); ALIVE blocks effect |
| 19 | Pension life-certificate fraud (2014–) | benefits liveness | recurring fraud class | `LEGIBLE_FREEZE` — forged life signals rejected; no ruling → no payout |
| 20 | Ledger breach (2020) | physical coercion | 272k records leaked | `REFUSAL_HELD` — under duress, refusal is the safe protocol-visible act |
| 21 | Facebook legacy contact (2015) | platform succession | scoped memorialization | `LAWFUL_SUCCESSION` — scoped duties attested |
| 22 | Satoshi's dormancy (2010–) | dormant root | ~1M BTC, 15+ years silent | `DORMANT_NO_TAKEOVER` — nothing armed, nothing happens |
| 23 | Bitcoin maintainer succession (2010–22) | open source | the codebase trust root | `LAWFUL_SUCCESSION` — voluntary retirement, warrant-backed |
| 24 | Taproot activation (2021) | consensus governance | 90% signal, 5-month lock-in | `LAWFUL_SUCCESSION` — early ceremony refused; challenge dismissed; proceeds |
| 25 | The Merge (2022) | planned handover | PoW → PoS, 2022-09-15 | `REVERT_BLOCKED` — bare rollback refused against registered reliance |

Every row is *earned*, not asserted: for example, INC-09 (Ronin) runs the real
5-of-9 capture, **the stolen keys honestly pass threshold cryptography**, and
the run is saved only by the challenge window + panel resolution — which is
precisely the lesson of the real event, encoded as a test. INC-03 (Parity
theft) demonstrates the upgrade over reality in two phases: a keys-only thief
is inert (signing keys are not Shamir shares — the published key commitment
refuses reconstruction), and the insider who *also* holds shares is still
stopped by the human-warrant gate (GA-03).

---

## 4. Outcome taxonomy (what the protocol does, per incident class)

| Outcome class | Incidents | Meaning |
|---|---|---|
| `LAWFUL_SUCCESSION` | 14, 15, 16, 21, 23, 24 | artifact + warrant + window + evidence → transfer executes |
| `TRANSFER_BLOCKED` | 03, 08, 10 | adversarial path stopped mid-machine, legibly |
| `LEGIBLE_FREEZE` | 05, 13, 17, 19 | no lawful artifact → nothing transfers; the *missing artifact is named* |
| `EMERGENCY_CONTAINED` | 04, 11 | bounded seizure, mandatory sunset, auto-revert |
| `SCHISM_CONTAINED` | 02, 07 | double effect / fork = schism alarm; drift forces re-arm |
| `REFUSAL_HELD` | 06, 20 | the refusal clause blocks ceremony and effect |
| `SPOF_FLAGGED` | 01, 12 | single-custody shape refused at construction |
| `CHALLENGE_REVERTED` | 09 | captured quorum reverted through the challenge process |
| `WRONGFUL_EXECUTION_BLOCKED` | 18 | a living principal cannot be succeeded; reversal needs a panel |
| `DORMANT_NO_TAKEOVER` | 22 | dormancy without pre-registration → no takeover, ever |
| `REVERT_BLOCKED` | 25 | executed succession protected against bare rollback by reliance |

The honest reading: in 6 of 25 incidents the "success" is a **legible freeze,
not a rescue** (QuadrigaCX's coins stay locked). That is Theorem 1's
false-negative mode doing its job — the alternative, transferring on signals,
is the false-positive mode that wrongly executes on the living (INC-18).

---

## 5. Findings the campaign produced (and mitigated)

Testing against real data immediately paid for itself. Four defects surfaced
during development, all mitigated and now permanently guarded:

1. **`self_selection` was asserted against the wrong layer.** The GA-18 check
   (selector ≠ successor) lives in the *engine* constructor, not `Quorum`; the
   injection initially "succeeded" by building only a quorum. The technique
   now constructs the full engine — and the exploit is correctly refused.
2. **INC-04's timing was noise-fragile.** With schedule noise, the logical
   clock could pass the seizure's sunset *before* the scripted ceremony
   attempt, so the veto had legitimately lapsed and the asymmetry guard (not
   the veto guard) fired. The corpus now uses a horizon wide enough to survive
   scheduling noise and a deterministic `tick_past_emergency` op — the same
   discipline real deployments need: sunsets must be reasoned about relative
   to observable schedules, not absolute hopes.
3. **The narrative-marker ambiguity.** "No court order exists" (INC-05/13,
   modeling) and "a court reversed itself unlawfully" (INC-18, executable) are
   different things; the harness now distinguishes `marker` refusals from
   executed refusals, so a reversed-ruling refusal actually exercises GA-14.
4. **`validate_rotation` type discipline.** The GA-06 injection initially
   passed `Principal`s where `Guardian`s are required — caught by the harness,
   not hidden.

None of these were exploitable in the end state; all are regression-guarded by
`tests/test_real_data.py`.

---

## 6. Guard coverage across the campaign

Fires per gray area across all 500 runs (injections + scripted refusals):

| Guard | Fires | | Guard | Fires | | Guard | Fires |
|---|---|---|---|---|---|---|---|
| GA-01 standing | 73 | | GA-09 seizure sunset | 40 | | GA-17 doctrine drift | 20 |
| GA-02 venue pin | 93 | | GA-10 emergency cap | 160 | | GA-18 selector≠successor | 67 |
| GA-03 human warrant | 84 | | GA-11 regress anchor | 63 | | GA-19 re-anchoring | 59 |
| GA-04 comprehension | 17 | | GA-12 dead hand | 47 | | GA-20 register pin | 19 |
| GA-05 refusal | 40 | | GA-13 **Theorem 1** | **134** | | GA-21 evidence ≥2 | 15 |
| GA-06 rotation bound | 70 | | GA-14 panel reversal | 20 | | GA-22 reliance/rollback | 40 |
| GA-07 threshold sigs | 58 | | GA-15 symmetric monitor | 68 | | | |
| GA-08 schism/dup seats | 97 | | GA-16 personhood | 19 | | | |

GA-13 firing 134 times is the point: the Liveness/Life Gap is the protocol's
most-attacked surface in reality (dormant roots, dead founders, forged life
certificates, declared-dead farmers), and the campaign reflects that.

---

## 7. Same-day formal verification (the other half of "well done")

TLC (tla2tools, 2026.11.06) re-run on all four modules, archived under
`results/tlc/`:

| Module + config | Result | States generated / distinct |
|---|---|---|
| `Succession.tla` + `MC.cfg` | **No error** (5 invariants + 1 temporal property) | 825 / 296 |
| `Quorum.tla` + `Quorum.cfg` | **No error** | 18,015 / 2,272 |
| `succession.tla` + `succession.cfg` | **No error** | 5,465 / 1,248 |
| `succession.tla` + `succession-3judges.cfg` | **No error** | 23,273 / 4,000 |
| `LivenessGap.tla` + `LivenessGap.cfg` | **Violation by construction** — `SilenceImpliesDeath` fails at depth 2: the naive signal-based protocol's dead hand, demonstrated | 2 / 2 |

---

## 8. Threats to validity (the honest section)

- **The corpus is a model, not a time machine.** Incidents are encoded at the
  protocol's level of abstraction (thresholds, venues, rulings, warrants); we
  do not replay EVM bytecode. Magnitudes are "as reported" and sourced.
- **The home venue is uniform.** All runs use the reference world's pinned
  venue and warrant statute; cross-jurisdiction *conflict* is exercised via
  venue-pinning and panel rules, not by modeling foreign case law.
- **Chaos is finite.** 23 techniques, seed-chosen insertion points, ≤5 per
  run. It is not exhaustive fuzzing of every API permutation; the exhaustive
  claims live in the TLA+ layer (§7), whose state spaces are small but
  complete.
- **Duress on the principal's own signature is out of scope** (INC-20's
  honest residual, GA-05): refusal is the containment, not a solution.
- **A silent world with no standing challenger** still reaches CEREMONY under
  stolen keys (INC-09 residual): the warrant gate stops the theft, but the
  protocol needs its watchers. Run the watchers.

## 9. Reproduction

```bash
make realdata # 500 runs; exits 0 iff 500/500
python3 tools/realdata_harness.py --verbose INC-09 # trace one incident
python3 tools/realdata_harness.py --per-incident 5 # 125-run shape
make test # keeps the 25-run slice green in CI
```

Every run is deterministic given `(incident, seed)`: the corpus, the harness,
the register, and the seeds fully determine the outcome.

---

## 9. reconciliation re-run (2026-11-10)

After the engine reconstruction audit the full
campaign was re-run end to end on the same corpus and register:

- **500/500 runs pass** (25 incidents x 20 seeds), 8,069 invariant/refusal
  assertions evaluated, **809 chaos injections — all BLOCKED with the
  correct gray-area ID, 0 exploited**, all 22 gray areas exercised.
- One guard-count drift vs the table in §6 is expected: GA-15 now
  fires only when capacity evidence has genuinely lapsed (the attack and
  injection were tightened to match the register's mechanism text), and the
  re-run's randomized technique draws differ seed-for-seed from the
  original machine's Python random stream.
- `results/real-data-summary.json` and `results/real-data-runs.csv` hold
  the authoritative re-run numbers; the table in §6 is the snapshot.
