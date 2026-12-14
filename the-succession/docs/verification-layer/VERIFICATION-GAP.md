# The Verification Gap: Three Open Problems

November 2026

The verification gap is the structural mismatch between what cryptography
can prove and what law must decide. It decomposes into three open problems.
None is solved by this protocol; the protocol is designed to *sit inside*
them honestly.

---

## Open Problem 1: Verification Asymmetry

**Statement.** Let V_c be the set of facts cryptography can verify
(signature validity, preimage knowledge, quorum attestation, key history)
and V_l the set of facts law must determine (death, incapacity, coercion,
identity of the person behind a key, residency, sanction status). For
succession-relevant facts, V_l ⊄ V_c: there are facts law must decide that
cryptography cannot in principle verify.

**Why it is open.** Zero-knowledge proofs shrink the boundary for
*attributes* (age, membership, solvency), but the boundary cases that
matter for succession -- is the keyholder alive, is the signature voluntary,
is this legal person the same as the registry entry -- are observations
about the physical and social world. No consensus protocol observes the
world; it only observes attestations about the world, and attestations have
authors with jurisdictions and interests.

**Manifestations in the register.** GA-02 (jurisdiction shopping),
GA-04 (emergency declared, not proven), GA-05 (dead man's delay), GA-08
(coercion window), GA-11 (successor preimage ambiguity), GA-20 (privacy of
world-observations).

**Protocol response.** The LegalityGate: activation requires a diverse
legal quorum (M-05, M-06) for exactly the facts in V_l \ V_c, and requires
key preimages for exactly the facts in V_c. The two proof systems are
composed, never substituted.

---

## Open Problem 2: Rollback Semantics of Sovereignty

**Statement.** Databases have transactions; blockchains have reorgs; but
*sovereignty* -- the authority to be the final word -- has no defined
rollback semantics. If a succession is executed and later a superior court
voids the legal event, what is the counterfactual? Who bears the loss
during the window in which the "wrong" successor held the root? Can a trust
root be *un-owned*?

**Why it is open.** Rollback requires a canonical state to roll back TO.
But the succession protocol's whole point is to choose the canonical state;
a competing legal reality (a higher court, a second forum, a fork) is by
definition a competing claim to canonicality. The DAO fork of 2016 resolved
this by splitting the ledger itself -- two truths, no rollback -- and the
split has never healed.

**Manifestations in the register.** GA-03 (schism), GA-06 (presumption-of-
death discrepancy), GA-12 (revocation race), GA-13 (quorum drift), GA-14
(registry fork), GA-21 (time-lock vs court order), GA-22 (res judicata
escape).

**Protocol response.** Order-and-attest: activation is totally ordered
after disputes and revocations (M-09), and finality attestations (M-15)
make the canonical registry definitionally immune to parallel legal
realities. Rollback exists only INSIDE the protocol (emergency post-hoc
review, M-04, rolling back to escrow), never across legal realities. The
residual -- a state that rejects the protocol's finality -- is declared,
not hidden (GA-10, GA-14 residual risks).

---

## Open Problem 3: Legitimacy Under Asymmetry

**Statement.** Verification asymmetry and unbounded legal latency mean a
succession protocol must sometimes act on incomplete verification (emergency
lane) or wait unboundedly (legality gate). Both choices can be illegitimate:
acting risks false succession; waiting risks permanent vacancy (Satoshi's
≈1M BTC are the standing demonstration that waiting can last forever).
There is no known decision procedure that assigns the *correct* trade-off
between false-positive successions and indefinite vacancies.

**Why it is open.** The trade-off is not technical but political-legal:
every jurisdiction answers it differently (1 year vs 7 years of absence;
affidavit vs exhumation), and the answer changes over time (Tornado Cash:
sanctioned 2022, rebuked 2024, delisted 2025). A protocol that hard-codes
one answer exports one jurisdiction's politics to everyone; a protocol
that parameterizes the answer invites capture of the parameter.

**Manifestations in the register.** GA-01 (standing), GA-04 (emergency
clause paradox), GA-07 (incapacity twilight), GA-10 (oracle capture),
GA-19 (sanctions clash).

**Protocol response.** Parameterize at genesis, per root, not per dispute:
the forum pre-commitment (M-02), the oracle-set diversity requirement (M-06)
and the reserve sizing (M-13) are chosen by the root while it is
unquestionably competent, and are hard to change afterward. The emergency
lane (M-04) never bypasses the gate; it adds a second key and an automatic
post-hoc review with rollback to escrow. The honest residual: there is no
configuration that is legitimate to everyone -- only configurations whose
trade-offs were explicit and pre-committed.

---

## Status

| Problem | Formalized? | Modeled? | Solved? |
| --- | --- | --- | --- |
| Verification asymmetry | yes (V_c / V_l partition) | LegalityGate in TLA+ + Python checker | no (open) |
| Rollback semantics of sovereignty | partially (ordering + attestation) | NoDualSovereignty invariant | no (open) |
| Legitimacy under asymmetry | no (political-legal) | emergency post-hoc review path | no (open) |

The Liveness/Life Gap theorem (`docs/FOUNDING.md` §2) is the unifying
result: 1 and 3 exist because life is legal; 2 exists because two legal
orders can both be lawful. Publication-quality formalization of all three
is Track A work (`roadmap.md`).
