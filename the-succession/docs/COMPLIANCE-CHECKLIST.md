# Compliance Checklist ( — method, not counsel)

Checklist for any real-world execution of an instrument under this project. Every
unchecked box is a stop. Every checked box cites its artifact. This checklist is a method
for organizing professional review, not a substitute for it.

## 1. Data protection & privacy

- [ ] No PII in any artifact published to the corpus (`docs/PRIVACY.md`).
- [ ] Ceremony material confirmed non-digital (`docs/RECOVERY.md`).
- [ ] Cross-border shard custody reviewed for data-protection exposure (paper with legal
      custodians is generally out of data-protection scope; verify in the pinned venue).
- [ ] If a venue treats hash-anchored records as processing of personal data, obtain
      counsel before anchoring.

## 2. Instrument formalities & human authorization

- [ ] Instrument formalities valid in the pinned venue: witnessing, notarization, capacity
      rules (`docs/LEGAL-FRAMEWORK.md` matrix, question 2).
- [ ] Statutory human-authorization requirements mapped to bounded warrants (M-03;
      GA-03) — the authorized officers are identified *before* the ceremony.
- [ ] Instrument executed with witnesses; identities recorded in the paper register.

## 3. Digital-asset & fiduciary-access statutes

- [ ] Digital-asset / fiduciary-access statute of each relevant jurisdiction reviewed
      (matrix, question 1) for recognition of register-based authority.
- [ ] Custodial-asset terms of service reviewed for beneficiary / legacy-contact
      mechanisms — terms of service are jurisdiction zero for custodial assets (S1,
      `docs/03-failure-scenarios.md`, The Locked Phone Estate).
- [ ] Ruling-artifact recognition reviewed against local court record rules (matrix,
      question 4).

## 4. Trust, estate & succession law

- [ ] Forced-heirship / reserved-share exposure mapped per asset class and jurisdiction
      (matrix, question 3); split rules applied where assets cross borders (GA-16).
- [ ] Dead-hand exposure checked: instructions binding the successor after the principal's
      incapacity are bounded (GA-12; M-03 warrants; S3, The Strategic Silence).
- [ ] Successor predecease / simultaneous-demise contingency declared (GA-14; S5, The
      Two-Country Corpse).
- [ ] Governing venue pinned once, at construction; no other forum filings planned by
      anyone in the quorum (M-02; GA-02).

## 5. Consent, capacity & reliance

- [ ] Principal capacity contemporaneous with execution — the comprehension attestation is
      a signed canonical summary, not a mood (M-04; GA-04).
- [ ] Refusal is a first-class transition, exercised or waived explicitly (M-05; GA-05).
- [ ] Symmetric capacity re-attestation interval declared (M-13; GA-15).
- [ ] Third-party reliance registration offered where third parties will deal with the
      successor (M-15; GA-22).
- [ ] No fee, consideration, or token exchange anywhere in the instrument (₨0 law, docs/06).

## 6. Security & disclosure

- [ ] Vulnerability reports: open a GitHub issue or contact a maintainer per
      [`GOVERNANCE.md`](../GOVERNANCE.md) — the corpus itself is hash-chained
      (`make ledger-verify`), so tampering is detectable (GA-20).
- [ ] Threat model re-read against the specific instrument's asset classes
      (`docs/THREAT-MODEL.md` — adversaries from wrongful successor to register poisoner).
- [ ] Drill calendar scheduled before instrument execution, not after
      (`docs/OPERATIONS.md`).

## 7. Project-level (this repository)

- [ ] Amendment procedure followed for corpus changes: proposal, 14-day challenge window,
      supermajority where required, ledger re-anchoring in the same change
      (`GOVERNANCE.md` §2).
- [ ] Provenance fields intact (`confirmed` / `reconstructed`) on all register entries.
- [ ] `make check`, `make test`, `make demo`, `make ledger-verify` all pass before any
      release.
