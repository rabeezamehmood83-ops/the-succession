# Contributing to The Succession

This repository is deliberately small, strict, and cheap to verify. Every
contribution must keep the corpus machine-checkable at ₨0 cost.

## Ground rule

The Succession eats its own cooking: changes to the corpus are governed the way
the protocol says trust-root changes should be governed — **explicit, attested,
challengeable, and time-locked**. See [GOVERNANCE.md](GOVERNANCE.md).

## 1. Proposing a new gray area (GA-xx)

A gray area is a decision or event in a succession process where the legal
answer and the cryptographic answer diverge, and where no existing entry covers
the divergence. A proposal is **accepted** only if it:

1. names a **concrete decision or event** (not a mood, not a vibe);
2. demonstrates **real-world friction** — a case, statute, incident, or a
   demonstrated toy failure — or explains why the friction is currently latent;
3. cannot be **dissolved by rephrasing** (i.e., it is not an existing entry in
   different words);
4. carries an **honest defense status** — `BLOCKED` only when a concrete guard
   in `succession/` plus a test in `tests/` enforce it; `MITIGATED` when damage
   is contained but not closed; `OPEN` when acknowledged unsolved. False
   BLOCKED claims are the register's cardinal sin.

Workflow: add the entry to `registry/gray_areas.json` following the schema in
`registry/README.md`, run `make check && make register-doc`, and open a pull
request. The generator rebuilds `docs/GRAY_AREA_REGISTER.md`; the validator
enforces coverage.

## 2. Proposing a mitigation (F-xx)

A mitigation is a **mechanism**, not an aspiration. Each mitigation must state:

- which pillar (`P-I`..`P-V`) enforces it;
- the mechanism in one paragraph precise enough to mock up;
- which gray areas it addresses (the validator enforces that every
  referenced gray area exists and that coverage stays total);
- its **residual risk** — what the mitigation does *not* solve. Mitigations without stated
  residual risk are rejected as marketing.

## 3. Changing the specifications (`specs/`)

- `scripts/spec_lint.py` must pass for all three module/config pairs
  (`make check`).
- If you have TLA+ Tools installed (free), run TLC on each config and report
  the result in the pull request. State the constant bounds you used.
- `specs/LivenessGap.tla` intentionally contains the FALSE claim
  `SilenceImpliesDeath` — the executable refutation of "signals substitute
  for rulings." TLC falsifying it is success, not failure. Do not "mitigation" it.
- Any **counterexample** TLC produces on a designed claim is a finding, not a
  failure: open an issue describing the trace, and propose either a spec
  refinement or a new gray area. Counterexamples closing the loop into the
  register is the entire point of Track B.

## 4. Integrity ledger discipline

`ledger/genesis.json` is a SHA-256 hash chain over the canonical corpus.

- After **any** merged change to hashed files, regenerate with
  `python3 scripts/succession_ledger.py init` in the same pull request.
- CI runs `verify` on every push; a mismatch means someone edited the corpus
  without re-anchoring it. This is deliberate: the corpus should notice when it
  has been touched.
- The protocol's own register discipline (GA-20) applies to the corpus too:
  silent rewrites are exactly what the chain exists to make visible.

## 5. Style

- Documents: Markdown, one idea per paragraph, no empty headings, no
  placeholder text.
- Data: UTF-8 JSON, 2-space indent, sorted by `id`.
- Scripts: Python 3 standard library only — the ₨0 law applies to tooling first.

## 6. Code of conduct baseline

Disagree about mechanisms, cite register entries, and remember the theorem:
liveness is cryptographic, life is legal. Discussions that collapse the two —
"the smart contract already decided" or "the court will figure it out" — are
exactly the failure mode this project exists to name.
