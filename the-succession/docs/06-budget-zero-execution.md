# 06 — The ₨0 Execution Law

**Track A + B · 2026-11-09 · CC-BY-4.0**

## The law

> Every artifact of The Succession must remain buildable, checkable, and
> verifiable using only free tools, free infrastructure, and open formats.

This began as a budget constraint (the project's founding resources are a
personal budget of a few thousand Pakistani rupees) and was promoted to a
**design law** on principle: a succession protocol whose verification
requires paid infrastructure can have its verification gatekept — and
gatekept verification is, at civilization scale, indistinguishable from no
verification. The ₨0 law keeps the protocol's trust assumptions aligned with
its thesis.

## The free-tool chain

| Need | ₨0 path | Used by |
|---|---|---|
| Corpus & docs | Markdown, open formats | everything |
| Validation tooling | Python 3 standard library only | `scripts/`, `succession/`, `tests/` |
| Integrity | SHA-256 hash chains, locally verifiable offline | `ledger/genesis.json`, `succession/log.py` |
| Formal checking | TLA+ Tools (open source, free download; JVM) | `specs/` |
| Version control | git; any free hosted tier | CI (`.github/workflows/check.yml`) |
| Publication | GitHub Pages (free), Zenodo (free DOI), arXiv / SSRN (free preprints) | Track A phase 2 |
| Typesetting | Overleaf free tier or Typst | workshop paper |
| Community | GitHub Discussions / public mailing list | governance |
| Long-term preservation | Software Heritage archival (free) | both tracks |
| Later: execution demo | public testnet with faucets (Anvil local / Sepolia) | `contracts/` (testnet-only) |

## What the law forbids

- **Paid legal filings** as a project dependency → the project publishes as
  *scholarship* (papers, model statutes) rather than litigating.
- **Paid audits** as a trust root → open review; the ledger lets anyone
  verify, which is stronger than paying someone to claim they did.
- **Proprietary or account-gated dependencies** anywhere in the verification
  path — the corpus must remain verifiable offline by a stranger with a
  laptop and Python.

## Why the law is a design virtue, not a hardship

1. **Permissionless verification is the thesis.** The Succession argues that
   legitimacy must be publicly checkable. A project that only its funders can
   check would refute itself.
2. **Friction reveals design errors.** Everything expensive to verify gets
   simplified until it is cheap to verify. The register is JSON, the spec
   lints in milliseconds, the ledger verifies offline — because the law gave
   no other option.
3. **It prices out capture.** Any party able to outspend the project could
   buy influence only over *words*, never over *checks*. The checks are the
   constitution here, and they are free.

## Compliance status

Everything in this repository currently complies: the reference
implementation, tests, demo, validators and ledger run on the Python
standard library with no network access; the TLA+ modules are plain
text; the corpus ledger is a JSON file anyone can re-hash; contracts are
source-only (no paid tooling in CI); CI runs on the free tier of a
public host. Any proposed artifact that cannot comply must either be
redesigned or be rejected — per GOVERNANCE, non-compliance is a
merge-blocking objection, not a style preference.
