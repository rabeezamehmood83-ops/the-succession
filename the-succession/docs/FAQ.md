# FAQ

**Isn't this science fiction?**
The fiction part is the timeline, not the mechanics. Keys outlive owners today; contracts
execute while estates freeze today; dead-man switches guess at death today. Every scenario
in `docs/03-failure-scenarios.md` (S1 The Locked Phone Estate, S2 The Recovering Founder,
S3 The Strategic Silence, S4 The Custodian's Quiet Coup, S5 The Two-Country Corpse) is
personal-scale on purpose: if the Gap bites a family, it bites a civilization.

**Why not just a smart contract?**
Because a smart contract is precisely the category error the theorem names: it converts
life into liveness. The corpus encodes the answer structurally — `effect()` accepts only a
RulingOracle-issued ruling (M-11, "Theorem 1 as code"), and `specs/LivenessGap.tla` models
the naive signal-based protocol so TLC can find the dead hand — the violation is kept, by
construction, as the demonstration (`specs/RESULTS.md`).

**If you have cryptography, why courts?**
Because courts are what "legitimate" means in the only legitimacy theory that survives
verification asymmetry — procedural contestability. Cryptography proves possession and
provenance; it cannot rule. The chain gives rulings integrity and memory; courts keep
legitimacy (`docs/04-judicial-architecture.md`). M-10 anchors every ruling in a registered
court, and the Regress (GA-11) is honestly open — anchoring moves the question, it does
not answer it.

**Is this anti-AI-safety or pro-AI?**
Neither. It is anti-*undesign*. The threat model
(`docs/THREAT-MODEL.md`) treats the wrongful successor and the emergency usurper as named
adversaries while insisting the transfer cannot be prevented — only made legitimate. Both
camps should find their objection in the register.

**Who is this for?**
Track A: lawyers, courts, and regulators who will meet these disputes. Track B: protocol
engineers who will build succession-adjacent systems. The register is useful to both even
if neither adopts the protocol.

**What does ₨0 mean practically?**
Every artifact runs on free tools and stdlib-only code; the ceremony is paper; publishing
is free-tier (docs/06). `make check && make test && make demo && make ledger-verify`
verifies the whole corpus offline with Python 3 only. No step of adoption requires
payment — which is also the capture-resistance argument.

**How do I know the corpus hasn't been tampered with?**
`ledger/genesis.json` is a SHA-256 hash chain over the canonical files. `make
ledger-verify` re-hashes everything offline; any silent edit of the register (GA-20) or
the specs is detectable by anyone, without trusting the maintainers.

**Why are some register entries marked "reconstructed"?**
The register was co-designed in a working session; entries GA-12…GA-22 were rebuilt in
 from the session record (`provenance: reconstructed`), while GA-01…GA-11 are
`confirmed`. IDs are stable; corrections are safe and welcome (`CONTRIBUTING.md`).
Misrepresenting provenance would be a small coup against the project's own thesis.

**Can I use this for my crypto estate today?**
No. No lawyer has reviewed anything, and executing an instrument without counsel in your
jurisdiction is exactly the predictable failure the register catalogs. Use the
jurisdiction matrix method (`docs/LEGAL-FRAMEWORK.md`) as a *diagnostic* with your lawyer;
treat nothing here as advice.
