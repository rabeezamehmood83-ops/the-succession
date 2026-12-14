# Glossary



| Term | Definition in this project |
|---|---|
| **Trust root** | The final authority from which all other verification derives — currently held by human institutions, migrating toward machine intelligence. |
| **The Succession** | The designed handover of that trust root. Lowercase "the succession" is the event; uppercase The Succession is this protocol project. |
| **Coup by inertia** | An undesired-yet-inevitable transfer that completes because no designed procedure existed to channel or contest it. |
| **Verification gap** | The growing space between what can be proven and what must be trusted, as the object of verification becomes machine intelligence. |
| **Verification asymmetry** | Open problem 1: every human instrument of verification is computationally weaker than its object, monotonically. |
| **Rollback semantics** | Open problem 2: the rules by which a transferred trust root could be withdrawn or restored. Currently undefined. |
| **Legitimacy under asymmetry** | Open problem 3: what "legitimate" means when no party comprehends the object of the transfer. |
| **Liveness (theorem sense)** | Evidence that a system is up and capable: heartbeats, signatures, challenge–response. |
| **Life (theorem sense)** | The legally operative status of a person or institution: alive, dead, incapacitated, competent. Established by adjudication. |
| **Liveness/Life Gap** | The core theorem: substituting a signal for a ruling on life/death/incapacity fails predictably (wrongful succession or dead hand). |
| **Wrongful succession** | False-positive failure: power transfers on a signal that the law would not recognize. |
| **Dead hand** | False-negative failure: power strands because a signal stopped while the legal right persisted. |
| **Principal** | The human (or institution) whose authority is being transferred. |
| **Trustee** | The machine system (or its operator) to or through which authority transfers. |
| **Register** | The institution — evidence, deliberation, adjudication, ledger — that rules on succession claims. In this repo, also the structured data: `registry/gray_areas.json` and `register/judicial-mitigations.json`. |
| **Ruling** | A final adjudicated decision by the register. The only thing that legitimizes a transfer. |
| **Signal** | Any cryptographic or technical event offered as evidence. Inputs, never verdicts. |
| **Emergency loan** | An emergency transfer that is permitted but must auto-expire and undergo retroactive review (M-09 Sunset Enforcement; machine-checked as `ProvisionalBounded` / `EmergencyPowersExpire`). |
| **Gray area** | A recorded, unresolved design problem (GA-01 … GA-22) in `registry/gray_areas.json`, each carrying a provenance flag (`confirmed` / `reconstructed`). |
| **Mitigation** | A designed mechanism (M-01 … M-15) addressing one or more gray areas; recorded in `register/judicial-mitigations.json`, each with a **mandatory residual risk** statement. Mitigations without stated residual risk are rejected as marketing. |
| **Schism** | The existence of two registers both claiming legitimacy; detected by M-08 Schism Alarm, resolved by procedure. |
| **Regress** | The problem that the register itself needs a succession protocol (GA-11 — the one gray area still `open` in the coverage matrix); bounded by M-10 Registered-Court Anchoring. |
| **Standing** | The right to invoke or contest a proceeding; granted, audited, revocable — never assumed (M-01 Standing Registry & Bond). |
| **Legitimacy ledger** | The integration layer (P-V SuccessionRegistry): one hash-chained log binding pillars to rulings; the protocol's sole transfer authority. |
| **Provenance flag** | Per-entry marker in `registry/gray_areas.json`: `confirmed` (named during the founding sessions) or `reconstructed` (finalized while building the implementation; reconciled against original notes pending sign-off). |
| **Track A / Track B** | Theory & law vs. engineering & formal methods — the two workstreams (`ROADMAP.md`). |
| **₨0 constraint** | Every artifact must run/build/verify with free, local, open tooling and zero budget — promoted from budget constraint to design law (docs/06). |
