# Related Work — Adjacent, Not Equivalent

Track A

Positioning rule: The Succession's novelty is *not* key management, *not* recovery, and
*not* digital-will tooling. It is the **designed, adjudicated, lawful transfer of a
trust root** — including the open problem that the verifier is weaker than the verified.
Every adjacent system below solves a subset and stops.

| Adjacent work | What it does | What it does *not* do (the gap The Succession fills) |
|---|---|---|
| **No More Ransom** (initiative, since 2016) | Aggregate free decryption tools for ransomware victims | Nothing about succession of authority; it is incident response, not transfer of the trust root |
| **BeyondCorp** (Google, 2011→) | Zero-trust: replace network perimeter with per-request verification | Assumes a *human institution* is the trust root; never asks who succeeds that institution |
| **CHERI** (capability hardware) | Memory-safe capabilities in hardware | Protects *within* a machine; silent on who holds authority *over* the machine |
| **Dead-man's switches / time-locks** (BTC `CLTV`/`CSV`, estate contracts) | Release on absence-of-signal | Pure theorem instances: signal substitutes for ruling; both failure modes (P-A, P-B) occur |
| **Social-recovery wallets** (e.g., smart-contract wallets with guardian quorums) | Threshold of guardians re-keys access | "Am I still me?" as configuration, not procedure: no standing, no dissent record, no appeal |
| **Shamir Secret Sharing + key escrow** | Split trust across custodians | Custodians hold *shares*, not legitimacy; no machinery decides disputes among them |
| **On-chain arbitration** (e.g., Kleros-style juror courts) | Decentralized adjudication of disputes | Generic dispute resolution; no theory of succession, no life/death/incapacity semantics |
| **Digital-will / estate services** | Legal instruments with digital execution | Legal-first but crypto-blind: cannot *consume* a ruling on-chain; two-truths divergence (S-2) |
| **Formal protocol verification (TLA+/TLA+, Isabelle)** | Machine-checked protocol logic | Tooling, not content: no published succession protocol existed to verify before this one |
| **AI governance / alignment agendas** | Shape what successors *want* | Governs construction of the successor; orthogonal to the *lawful transfer of authority to* it |

## The three-sentence version

Every recovery scheme answers "who holds the shares?" — none answers "who decides, with
standing and appeal, when the holder is gone?". Every zero-trust architecture verifies
requests against a trust root — none defines the root's own succession. Every arbitration
system adjudicates disputes — none has semantics for the life, death, or incapacity of
the *principal whose authority is the dispute*.

## Novelty checklist (to re-verify before publication)

- [ ] Search academic indexes (Google Scholar, DBLP, arXiv) for: cryptographic succession,
      trust root transfer, adjudicated key recovery, legal-technical succession protocol.
- [ ] Search patent literature (Espacenet, Google Patents) for succession-of-authority
      protocols with adjudication.
- [ ] Search standards bodies (IETF drafts, W3C, ISO/IEC JTC 1) for trust-root lifecycle
      governance beyond rotation.
- [ ] Confirm no deployed system implements ruling-consuming transfers (as opposed to
      signal-triggered ones).

If any search turns prior art: record it here, re-scope the claim, and update the
register. The project's honesty is worth more than its novelty.
