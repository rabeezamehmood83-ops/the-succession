# The Succession — Compliance Checklist

*. What a deployment must satisfy beyond the code. Status:
✅ designed in this repo · ◐ partially (pre-committed, needs jurisdiction
work) · ⬜ open.*

## 1. Estate & succession law

- ✅ **Death/incapacity decided by a court, never by keys** — the doctrine
  and INV1 encode it; a deployment must map the chartered forum onto a real
  court with probate jurisdiction.
- ◐ **Formal validity of the charter** — wills/trusts have formalities
  (witnesses, capacity, revocation). The charter is designed to be executed
  as a trust instrument; jurisdiction-specific drafting is required.
- ◐ **Forced heirship / elective share** — some jurisdictions override
  dispositions; the charter's forum binding (F01) must be checked against
  the decedent's domicile at death.
- ⬜ **Recognition of rulings across borders** — comity ratification (G02)
  is modeled; actual treaties (Hague et al.) are jurisdiction work.

## 2. Custody & key management

- ✅ **Threshold custody with verifiable distribution** — k-of-n Shamir +
  hash commitments; documented upgrade path to prime-order-group VSS.
- ✅ **No single point of custody** — QuadrigaCX pattern forbidden by
  construction (the protocol holds no root secret).
- ◐ **Guardian operational security** — out of scope for the protocol,
  mandatory for deployment (guardian onboarding, attestation, insurance).

## 3. Data protection & transparency

- ✅ **Minimal personal data on-registry** — the registry stores hashes,
  outcomes, and actor ids; evidence stays off-registry, hash-anchored.
- ◐ **Right-to-erasure vs append-only registry** — personal data must be
  minimized so that immutability (INV10) does not conflict with GDPR-style
  erasure; names belong off-chain.
- ✅ **Public transparency** — all rulings hash-linked and public (F13).

## 4. Cross-border operations

- ✅ **Guardian diversity requirements** (F06) — simulated across 7
  jurisdictions; deployment needs real diversification plus seizure-risk
  assessment (G20).
- ◐ **Sanctions/AML screening of parties** — the standing check (INV8) is
  the natural hook; screening providers are out of the ₨0 scope.

## 5. AI successor legality (G11)

- ⬜ **No jurisdiction yet grants succession standing to software.** The
  protocol verifies an AI successor's key and honors the charter's switch
  (`ai_successor_allowed`), but lawful recognition is an open problem the
  project explicitly records rather than pretends to solve.

## 6. Audit & assurance

- ✅ Reproducible test engine (528 executions, deterministic seeds).
- ⬜ Independent security audit before any real-value deployment.
- ⬜ Formal model checking of `specs/succession.tla` on a standard JVM
  (sandbox limitation documented in `docs/TEST-REPORT.md` §3).
