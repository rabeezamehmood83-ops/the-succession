# The On-Chain Judiciary: Four Pillars, Fifteen Mitigations

November 2026

Succession is a dispute waiting to happen. A protocol that cannot resolve
disputes cannot survive its first contested death. The on-chain judiciary
is the dispute-resolution layer: structured like a court system, executed
like a state machine, and bounded by the same legality gate as everything
else.

## The Four Pillars

### P1 -- Standing and Bonds
Nobody argues for free and nobody argues forever. Standing is earned by
posting a bond (M-01), routed through a pre-committed forum (M-02), and
bounded by an escalation ladder with hard deadlines (M-07).

### P2 -- Rulings, Diversity and Gates
The legality gate's input is a ruling set: committed before reveal (M-03),
posted against stake (M-05), spanning jurisdictions with no common
supervisor (M-06), and screened at the door for sanctions status (M-14).

### P3 -- Delayed Finality
Every activation waits (M-09); emergencies wait too, with a second key and
post-hoc review (M-04); and resolution ends the matter with a finality
attestation no later forum can reopen (M-15).

### P4 -- Custody and Estate Mechanics
The physical layer of succession: sharded custody with duress keys and
dead-man triggers (M-08), identity binding of key to legal person (M-10),
a canonical registry with zero-knowledge entitlement (M-11), trusteeship
presumption (M-12), and statutory reserve escrow (M-13).

## The Fifteen Mitigations

| Mitigation | Pillar | One-line mechanism | Key gray areas |
| --- | --- | --- | --- |
| M-01 Standing Bond | P1 | standing = posted bond, forfeited if dismissed | GA-01, GA-02, GA-07 |
| M-02 Forum Pre-commitment | P1 | forum + governing law mitigated at genesis | GA-02, GA-06 |
| M-03 Commit-Reveal + Snapshot | P2 | oracle set snapshotted; rulings sealed until window ends | GA-03, GA-09, GA-13, GA-20 |
| M-04 Emergency Dual-Key + Review | P3 | emergency never bypasses the gate; post-hoc rollback to escrow | GA-04 |
| M-05 Oracle Staking/Slashing | P2 | collusion must outbid stake x detection probability | GA-04, GA-09, GA-10 |
| M-06 Jurisdictional Diversity | P2 | quorum must span jurisdictions, no common supervisor | GA-03, GA-06, GA-10 |
| M-07 Escalation Deadline | P1 | dispute ladder with hard steps; stall = dismissal | GA-01, GA-22 |
| M-08 Custody Ceremony | P4 | shards, duress keys, dead-man trigger | GA-05, GA-07, GA-08, GA-21 |
| M-09 Activation Ordering | P3 | revoke beats activate; activation after the window | GA-05, GA-12, GA-21 |
| M-10 Identity Binding | P4 | key fingerprint + legal-person hash, both required | GA-11 |
| M-11 Canonical Registry + ZK | P4 | one registry by definition; ZK entitlement proofs | GA-11, GA-14, GA-20 |
| M-12 Trusteeship Presumption | P4 | successor is successor-trustee, not absolute owner | GA-15 |
| M-13 Statutory Reserve Escrow | P4 | pre-committed liquidity for heirship/elective/tax claims | GA-16, GA-17, GA-18 |
| M-14 Sanctions Gate | P2 | screen at the door; escrow, never confiscate | GA-19 |
| M-15 Finality Attestation | P3 | on-chain res judicata; relitigation refused at the door | GA-03, GA-12, GA-14, GA-21, GA-22 |

## How the pillars compose

A disputed succession runs: standing check (P1) -> ruling collection under
commit-reveal with a snapshotted diverse oracle set (P2) -> resolution with
delayed finality and attestation (P3) -> execution through custody and
estate mechanics (P4). Each pillar can fail safely into the next: a stalled
dispute auto-dismisses (P1), a detected collusion is slashed and retried
(P2), an attested outcome binds all later forums (P3), and execution
mechanics never re-open substantive questions (P4).

## What a dispute cycle looks like (protocol view)

1. Dispute raised with bond against the pre-committed forum. Oracle set
   snapshotted. Activation frozen (DisputeRespect).
2. Rulings committed during the commit window; revealed after it closes.
3. Diverse quorum reached -> resolution; or ladder deadline -> dismissal
   with bond forfeiture.
4. Resolution attested; canonical registry bound; relitigation refused.
5. Activation (or rollback-to-escrow for rejected emergencies) executes in
   total order after the window.

Measured properties of this cycle under the full mitigation stack (from
`report/test-report.md`): no reachable dual-sovereignty state, no
activation without a confirmed legal event, no activation under open
dispute, vacancy bounded at the legal floor + 1 step, and every registered
gray area except GA-10 fully neutralized (GA-10: mitigated, declared).

## Governance of the judiciary

See `GOVERNANCE.md` for who changes the parameters (bond sizes, ladder
lengths, oracle membership) and under which procedure. The judiciary's own
disputes -- about the judiciary -- are resolved by the same ladder at one
level higher, ending in the re-genesis covenant as the final backstop.
