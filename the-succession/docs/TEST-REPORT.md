# The Succession — Test Report

**Run date:** 2026-11-10 · **Toolchain:** Python 3.12 (stdlib + `cryptography`), ₨0 · **Verdict: ALL GREEN**

## 1. Headline numbers

| Metric | Value |
|---|---|
| Unit tests (crypto + protocol semantics) | 31 run, 0 failed |
| Scenario executions (22 register entries x 24-combo grid) | **528** |
| Invariant checks evaluated (after every protocol step) | **1440** |
| Failed checks | 0 |
| Runtime | 0.62 s |

The ≥500 mandate: every one of the 528 executions replays a gray-area
register entry against a protocol instance whose parameters are anchored
in documented real cases (§4), sweeping quorum k∈{3,4,5}, adversary
presence, shard-destruction policy and escrow policy. Seeds are derived
deterministically from the entry id, so the run is reproducible.

## 2. Per-entry results

| ID | Gray-area case | Real-case anchor | Execs | Checks | Failed |
|---|---|---|---|---|---|
| G01 | The Standing Problem | `quadrigacx` | 24 | 96 | 0 |
| G02 | Jurisdiction Shopping | — | 24 | 48 | 0 |
| G03 | The Schism Scenario | `dao` | 24 | 84 | 0 |
| G04 | Emergency Clause Paradox | — | 24 | 120 | 0 |
| G05 | Rollback Sovereignty | `mtgox` | 24 | 84 | 0 |
| G06 | The Hibernating Principal | — | 24 | 72 | 0 |
| G07 | Guardian Mass Extinction | `parity` | 24 | 48 | 0 |
| G08 | Heir Renunciation | — | 24 | 36 | 0 |
| G09 | Multiple Heirs, Split Root | `prince` | 24 | 48 | 0 |
| G10 | The Unborn / Minor Heir | — | 24 | 48 | 0 |
| G11 | AI Successor Legality | — | 24 | 24 | 0 |
| G12 | The Corrupted Shard | — | 24 | 48 | 0 |
| G13 | Colluding Guardian Subset | — | 24 | 48 | 0 |
| G14 | Court Order vs Charter | — | 24 | 144 | 0 |
| G15 | The Revived Principal | `darwin` | 24 | 48 | 0 |
| G16 | Challenge After Finality | `jennens` | 24 | 72 | 0 |
| G17 | Freeze Forever | — | 24 | 72 | 0 |
| G18 | Panel Capture | — | 24 | 72 | 0 |
| G19 | Evidence Forgery | `aretha` | 24 | 48 | 0 |
| G20 | Cross-Border Shard Seizure | `thodex` | 24 | 60 | 0 |
| G21 | Successor Key Compromise | `thodex` | 24 | 48 | 0 |
| G22 | Protocol Migration | `parity` | 24 | 72 | 0 |

## 3. Engineering findings written back into the code

1. **Feldman VSS over Z_p\* is unsound for this field layout** — share
   values live in Z_p (Lagrange field) while `g`-exponents live in
   Z_{p-1}; `g^{f(x) mod p} != prod (g^{a_j})^{x^j}` whenever `f(x) >= p`.
   Caught by unit tests, mitigated by switching to per-share hash commitments
   (`H("x|y")`) with the root fingerprint as the algebraic backstop at
   reconstruction. Production upgrade path: prime-order group matched to
   the field (`succession/crypto.py::share_commitment`).
2. **Re-sharding is a root-touching ceremony** — an earlier draft allowed
   rotation without a quorum; the tests forced it through the same
   INV4/INV7 gates as succession (`SuccessionProtocol.reshard`).
3. **Shard destruction at succession is a one-way door** — with
   `destroy_shards_on_succession = true`, a granted nullity after a
   John-Darwin-style revival cannot restore the root (G05/G15). The
   charter must pre-commit consciously; both branches are tested.
4. **Unanimous multi-heir consent deadlocks on one holdout** (G09, the
   Prince-estate pattern); the gate records it instead of bypassing it.
5. **TLC could not run in this sandbox** — the model checker binary
   parses even a textbook 6-line module with a JVM NPE in this
   environment; `specs/succession.tla` + `succession.cfg` ship for
   reproduction on a standard desktop JVM. The identical invariants
   (TypeOK, LifeGap, NoSilentRollback, FreezeBounded, NoRevivalByHeartbeat)
   are enforced and tested by the Python engine.

## 4. Real-case anchors driving the executions

| Case | Years | Key reported figures | Lesson encoded |
|---|---|---|---|
| QuadrigaCX collapse | 2018-2019 | users affected: 115,000, liabilities cad: 215,700,000, owed usd reported: 190,000,000 | Single-point key custody + no lawful succession path = total loss even before fraud is considered. |
| Parity multisig freeze | 2017-11-06 | eth frozen approx: 513,000, usd reported low: 150,000,000, usd reported high: 280,000,000 | Code-level guardianship with no migration/judiciary path freezes assets permanently — availability without legitimacy. |
| The DAO exploit and Ethereum fork | 2016-06/07 | eth drained approx: 3,600,000, fork block: 1,920,000 | A schism resolved by social consensus, not by any registry — exactly what F05 exists to avoid. |
| Mt. Gox collapse and partial resurrection | 2014-2024 | btc lost reported: 850,000, btc recovered 2014: 200,000, btc distributed approx: 140,000 | 'Final' loss judgments can be reversed by recovered facts — rollback semantics must be pre-committed. |
| Jennens v Jennens | 1798-1915 | duration years: 117, start: 1,798, end: 1,915 | Unbounded challenge windows destroy estates; bounded ones entrench errors. The window length is a legal parameter, not a crypto one. |
| John Darwin ('Canoe Man') | 2002-2008 | missing years: 5, declared dead year: 2,003, returned year: 2,007 | Death declarations are legally reversible; asset transfers executed on them may not be. Protocol must pre-commit (F03/F08 tradeoff). |
| Prince estate | 2016-2022 | probate years approx: 6, estate usd reported low: 150,000,000, estate usd reported high: 300,000,000 | Multiple heirs + intestacy = multi-year high-value deadlock. Unanimity rules magnify it. |
| Aretha Franklin estate | 2018-2023 | dispute years: 5, wills found: 3 | Evidence authenticity disputes are core estate reality; hash-anchored evidence timestamps them (notarizes them), the court still decides. |
| James Howells lost drive | 2013-2025 | btc reported: 8,000 | Key loss with no guardian structure is unrecoverable regardless of legal effort — availability is cryptographic. |
| Thodex / Faruk Fatih Özer | 2021-2023 | usd reported: 2,000,000,000, sentence years symbolic: 11,196 | Cross-border flight plus sole key control: no forum had the keys and the keys had no forum. |

## 5. Scope honesty

- This is a **reference implementation**: it validates protocol SEMANTICS
  (gates, channels, state machine, registry integrity). It is not audited,
  not consensus-integrated, and not production cryptography.
- 'Real data' means parameterizations and narratives drawn from documented
  public cases; no live system executed these tests and no figures above
  are legal findings of this project.
- Invariants checked per execution: INV1 (Life-Gap), INV2 (no silent
  rollback), INV3 (freeze bounded), INV6 (canonical uniqueness),
  INV10 (registry integrity) — plus per-scenario adversarial rejections.
