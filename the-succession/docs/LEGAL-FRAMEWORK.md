# Legal Framework ( — DRAFT, NOT LEGAL ADVICE)

> **Disclaimer.** Nothing in this repository is legal advice; see
> [`DISCLAIMER.md`](../DISCLAIMER.md). No lawyer has reviewed any artifact. Every legal
> artifact here is a draft for discussion with qualified counsel in a specific
> jurisdiction. Using anything here without counsel is a predictable failure mode of
> exactly the kind the register catalogs.

## Why law is load-bearing, not decorative

The theorem (docs/02) makes law a protocol dependency: death, incapacity, and competency
are judicial determinations. A protocol that cannot speak to courts cannot execute a
*legitimate* succession — it can only execute a seizure with better bookkeeping. That is
why Pillar II is a Ruling Oracle and why M-11 (Ruling-Only Effect) is Theorem 1 as code.

## The jurisdiction matrix (method, )

Rows: **asset classes** (custodial accounts, self-custodied keys, contractual rights,
real property, IP, data). Columns: **jurisdictions** (starting set: the principal's
domicile, each asset's situs, each quorum member's domicile, the pinned venue).

Cells answer four questions:

1. Does a digital-asset or fiduciary-access statute recognize register-based authority?
2. Are electronic instruments valid for estate/agency purposes — and what human
   authorization do statutes of this weight demand (GA-03; M-03 warrants)?
3. What forced-heirship or reserved-share rules override instrument freedom (GA-16
   split rules)?
4. Do courts recognize structured ruling artifacts — and what plurality do reversing
   rulings need (M-12)?

The matrix is a *method* before it is a dataset: ships the question set, not filled
cells. Filling cells per jurisdiction is Track A outreach work (ROADMAP A6). Jurisdiction
shopping (GA-02) is an attack on the protocol, not a feature: the venue is pinned once, at
construction (M-02), and this project's own filings follow the same discipline.

## Model statute outline (what a jurisdiction would enact)

Six sections, as an outline for counsel — each maps to a mitigation the corpus already mocks up:

1. **Definitions.** Register, ruling artifact, signal, epoch, succession instrument.
2. **Register recognition.** A register maintained under an instrument is admissible as a
   record of authority and intent; silent edits are answered by digest pinning (M-07).
3. **Ruling-only effect rule.** No transfer of the kind governed here may be effected on
   a cryptographic predicate over signals; lawful life-status is a judicial
   determination. *(Theorem 1 as statute — M-11. The signal is admissible as evidence
   only.)*
4. **Ruling artifact standard.** Courts may issue structured, signed, hash-chained
   ruling artifacts; conforming artifacts are presumed authentic; reversing rulings
   require a panel of at least three distinct judges (M-12).
5. **Standing registry.** Standing is an explicit, audited, revocable record; unregistered
   challengers are rejected at filing; bonds must not exclude legitimate poor challengers
   (M-01 — the residual risk is stated in the register).
6. **Sunset rule for emergency powers.** Any emergency authority invoked under this act
   carries a mandatory expiry and a capped horizon, with auto-revert of unreviewed
   seizures (M-09 — GA-09/GA-10 as statute).

## Compliance and disclosure

- Domain-by-domain checklist: [`COMPLIANCE-CHECKLIST.md`](COMPLIANCE-CHECKLIST.md).
- Professional legal review is **deferred**, not done: the free alternatives (law-clinic
  review, open review) are named in `docs/COMPLETENESS-AUDIT.md` required item 3.
