# The Succession — Legal Map & Compliance

Strategic posture: **the protocol degrades into court process; it never attempts to
replace it.** Corollary C3 of the Liveness/Life Gap Theorem is a legal-strategy
decision, not just a design decision: systems that bypass probate get litigated into
fragments (Family A evidence); systems that feed probate clean evidence get obeyed.

---

## 1. Doctrine: Capability vs Ownership

- Ownership of estate assets passes under the *pinned jurisdiction's* succession law —
  wills, intestacy, trusts, community-property rules. The protocol has no opinion.
- The protocol moves *capability* (keys, admin rights, custody control) and produces a
  court-usable evidence record for the ownership determination.
- Rule: **capability transfer without an LCE is void by construction** (there is no
  state-machine edge for it), which is what makes the protocol *law-compatible* rather
  than law-evasive.

## 2. Jurisdiction Matrix ( study set)

| Jurisdiction | Governing frame | Digital-asset friction | Protocol interface |
| --- | --- | --- | --- |
| United States | State probate code + RUFADAA (adopted by a large majority of states since 2016) | Fiduciary access to digital assets is mediated by statute + custodian ToS; direction-of-access conflict is documented | LCE registry accepts RUFADAA-compliant instruments (court-certified trusteeship/estate documents); jurisdiction pin names the state |
| United Kingdom | Wills Act 1837 formalities; *AA v Persons Unknown* [2019] EWHC 3556 (Comm) established crypto-assets are property | Property status is settled; testamentary formalities (signature/witness) are the constraint | Intent documents carry witness-attestation annexes so they can be admitted into probate unchanged |
| Germany | BGB Erbrecht; Erbschein (certificate of inheritance) issued by the Nachlassgericht | Banks/custodians require the Erbschein before any transfer — months of latency, documented | Δcourt parameter absorbs Erbschein latency; LCE registry accepts the Erbschein directly |
| India | Indian Succession Act 1925; succession certificates from district courts | Exchanges require succession certificates + KYC before releasing; documented multi-month processes | Same as DE: LCE = succession certificate; pin names the district |
| Pakistan | Succession Act 1925 (shared colonial-era statute); NADRA Succession Certificate process | Digital-custody release similarly gated on certificates; NADRA digitalization reduces latency | LCE = NADRA/court certificate; pin names province; Δcourt tuned to observed NADRA timelines |

The pattern across all five: **the law already has a finding procedure; what is missing
is a machine-verifiable bridge that carries the finding into the protocol.** The LCE
registry is exactly that bridge, which is why the theorem says it is load-bearing.

## 3. Case-Law and Incident Anchors (used as test corpus)

The 24 documented cases in `tests/families/cases/real_cases.json` span custody death
(QuadrigaCX), multisig governance death (Parity), operational key compromise (Mt. Gox,
Bybit, DMM Bitcoin), phishing chains (Ledger breach → victims), procedural freezes
(RUFADAA-class friction, Erbschein, succession certificates), and positive controls
(Ethereum Merge — a designed, executed succession of consensus sovereignty).
Each case carries provenance pointers in the corpus file.

## 4. Compliance Checklist

| # | Item | Status |
| --- | --- | --- |
| 1 | No token, no fee, no profit model in → minimal securities-surface | By design (audit: EXTRA) |
| 2 | No custody of user assets in (non-custodial escrow design only) | By design |
| 3 | Privacy: on-chain artifacts are hashes/pointers, not documents | Implemented |
| 4 | Data protection: no personal data on-chain; intent documents off-chain, hash-locked | Implemented |
| 5 | AML/KYC: delegated to pinned courts and instruments (protocol adds no money-transmission) | Design position |
| 6 | Testamentary formalities: witness annexes on intent documents | Design (UK row above) |
| 7 | Cross-border: conflict-of-laws note required per estate pin | Design |
| 8 | Record retention: precedent ledger is the retention mechanism | Implemented |
| 9 | Consumer protection: contest window + bonds + appeal | Implemented (GOVERNANCE §3) |
| 10 | Accessibility: plain-language intent requirement (MITIGATION-04) | Design |
| 11 | Machine-executor authorization language in intent documents | Design (GOVERNANCE §3.6) |
| 12 | Legal review of jurisdiction matrix before any live use | ROADMAP Track B gate |

## 5. What Could Make a Court Reject the Protocol

1. Intent documents failing testamentary formalities → witness annexes (item 6).
2. The estate contract being characterized as an illegal testamentary substitute in
   some jurisdictions → the escrow model transfers capability, not ownership; the
   position is documented for future counsel review (ROADMAP Track A, legal memo).
3. A court demanding exclusive control → protocol's degradability (court takes over
   via ledger evidence) answers it.
4. Data-protection objections to on-chain pointers → hashes only; is clean.

## 6. Strategic Note (the 50-year view)

Law changes by precedent; precedent needs cases. The register's Standing Problem
(`GA-01`) exists because no jurisdiction has yet decided a *machine-successor*
succession dispute on a clean record. The precedent ledger is designed to manufacture
the clean record. When the first case arrives, the side with the evidence infrastructure
writes the precedent. This document — and the ledger — are how The Succession intends
to be that side.
