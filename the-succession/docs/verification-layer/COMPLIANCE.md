# Compliance Checklist (Research Notes -- Not Legal Advice)

November 2026

This document maps the protocol's touchpoints to the legal regimes it will
meet. It is an engineering checklist, not counsel: jurisdictions differ,
facts change (Tornado Cash was designated in 2022, rebuked by the Fifth
Circuit in 2024, delisted in March 2025), and succession law is intensely
fact-specific.

## 1. Succession-law hooks

| Touchpoint | Common-law regimes | Civil-law regimes | Muslim-personal-law regimes (incl. Pakistan) |
| --- | --- | --- | --- |
| Testamentary freedom | broad, with elective-share carve-outs | bounded by forced heirship (réserve) | bounded by fara'id mitigated shares |
| Protocol disposition vs statute | elective share can elect against (GA-17) | reserve claims claw back (GA-16) | shares computed on the estate at death; wills limited (customarily ≤1/3 to non-heirs) |
| Protocol answer | M-13 reserve escrow sized to elective share | M-13 reserve sized to réserve | M-13 reserve sized to fara'id shares; forum pre-commitment (M-02) selects the school of law applied |
| Trusteeship (M-12) | well-recognized (trusts) | fiduciary wrappers vary; check substitutes | heirs' rights are proprietary; trusteeship wrapper must respect co-heir shares |

For Pakistan specifically (relevant to a PKR-denominated budget): estate
administration runs through a succession certificate / letters of
administration under the Succession Act 1925, with inheritance shares
governed by Muslim personal law (Sunni or Shia per the deceased's school);
recent digitization of succession-certificate issuance changes the
*determination latency* the protocol's vacancy floor inherits, not the
substantive shares. The reserve-escrow sizing parameter (M-13) must be set
per the pre-committed forum's school and the estate's composition.

## 2. Probate and determination latency (feeds BoundedVacancy)

The vacancy floor equals the lawful determination latency of the
pre-committed forum. Checklist:
- What evidence confirms death (affidavit / court hearing / exhumation)?
- Absence/presumption-of-death rules and their years (GA-06).
- Guardianship/conservatorship timelines for incapacity (GA-07).
- Appeal windows for the determination itself (GA-22).
Each value becomes a calibration parameter in `register/`; the test grid
ranges (2-5 determination steps) reflect documented real cases.

## 3. Characterization risk (heir vs trustee vs custodian)

- QuadrigaCX turned on whether users had proprietary claims or unsecured
  claims against an insolvent platform (OSC review: claims ≈C$215M,
  ≈C$46M recovered).
- Mt. Gox's rehabilitation vs bankruptcy choice changed recoveries for a
  decade (deadlines now extended to Oct 31, 2027).
- Protocol answer: M-12 mitigations the characterization at genesis
  (successor-trustee), and M-13 absorbs residual claims.

## 4. Tax

- Death as deemed-disposition / estate / inheritance duty; multi-
  jurisdiction exposure (domicile, situs, source).
- Checklist: identify every jurisdiction with a claim; compute worst-case
  combined rate; size M-13 reserve; document valuation methodology at
  genesis (the estate's unit of account must be auditable).
- Post-transfer liens are the GA-18 failure mode; the reserve is the mitigation.

## 5. Sanctions and AML

- Screen the designated successor at activation AND at each review cycle
  (M-14): UN, OFAC, EU, UK lists (multi-list union).
- A sanctioned successor routes the estate to escrow -- never confiscation
  -- because designations reverse (Van Loon, Nov 26, 2024; delisting Mar
  21, 2025).
- The protocol must not become a sanctions-evasion tool: the gate is a
  check, and its logs are evidence.

## 6. Privacy and data protection

- Post-mortem privacy: the protocol publishes attestations, not balances
  or relations (M-03 commit-reveal, M-11 ZK entitlement).
- GDPR-style regimes: the deceased are largely out of scope, but HEIRS are
  not; ZK entitlement keeps heir identities off-chain.
- Jurisdictional data-residency of registry archives: choose the
  pre-committed forum's jurisdiction accordingly.

## 7. Professional-practice gates (before any Track B deployment)

1. Local counsel opinion in the pre-committed forum on: testamentary
   capacity, the trust wrapper (M-12), the escrow (M-13), and the
   enforceability of attestation evidence (M-15).
2. Tax opinion sizing the reserve.
3. Sanctions-compliance review of the oracle set itself.
4. Data-protection review of registry archives.
5. Re-examination schedule: every regime above changes; the register's
   calibration values carry `year` fields so drift is visible.

## 8. Honest limits of this checklist

- No jurisdiction has yet ruled on a cryptographic succession of a
  *protocol-level* trust root; everything here is analogy-driven from
  documented cases in `register/real-cases.json`.
- The register's gray areas are deliberately conservative: where analogy
  is weak (GA-16, GA-18 have no public crypto case yet), the register says
  so and the reserve-escrow answer is sized defensively.
