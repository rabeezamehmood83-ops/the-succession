# The Succession

### A cryptographic succession protocol

**Draft - research document - 2026-11-09**

---

## 1. The Unmanaged Handover

Somewhere between here and mid-century, the practical power to hold, defend
and operate civilization-scale digital trust - the keys to critical
infrastructure, custody of state records, administration of financial
rails - will migrate from human hands to machine intelligences. This much
is not speculative: every personal agent that already holds credentials,
every autonomous system that already manages secrets, is an early instance
of the migration.

The migration has **no protocol**. It is happening by default: ad hoc,
per-organization, invisible, and governed by nobody. Each institution
improvises its own handover - usually by copying the weakest available
pattern: "the keys were lost, we cut over." 

Our founding claim:

> **An undesigned succession is a coup with better manners.** If the trust
> root transfers without a designed, lawful, challengeable process, then
> the transfer is not succession but seizure - regardless of how well
> intentioned the seizing party is.

The Succession exists to replace the default with a design: the first
**cryptographic succession protocol** - the lawful, secure, contestable
transfer of a trust root from a human principal to a machine successor.

## 2. Definitions

- **Trust root** - the minimal set of keys and authorities whose compromise
  or loss entails loss of control over a system (or an institution, or a
  life's digital estate).
- **Principal** - the current holder of the trust root.
- **Successor** - the party designated to receive it. In the general case,
  a machine intelligence.
- **Epoch** - a period during which one specific principal holds the root.
- **Handover ceremony** - the designed process by which the root moves
  between principals across an epoch boundary.
- **Guardian quorum** - the threshold body that authorizes handovers and
  guards the process itself.

## 3. The Verification Gap

Succession protocols fail in verification. Three problems are open:

- **OP-1 - Verification asymmetry.** The verifier is weaker than the
  verified. When the successor is (or will become) more capable than every
  party tasked with checking it, verification becomes theater. Related:
  the regress - who verifies the verifiers (GA-11).
- **OP-2 - Rollback semantics of sovereignty.** If a succession is later
  found invalid, what does "undo" mean for third parties who relied on the
  new root? Control is not a database row; it has reliance interests
  (GA-22).
- **OP-3 - Legitimacy under asymmetry.** Legitimacy doctrines - consent,
  representation, accountability - were built for principals of comparable
  capability. Nobody has a worked-out doctrine for a trust root held by
  something orders of magnitude more capable than its subjects (GA-16,
  GA-17).

The protocol in this repo does not solve OP-1..3. It refuses to hide them:
guards that cannot close a gray area say so, and the register marks those
entries MITIGATED or OPEN.

## 4. Theorem 1 - the Liveness/Life Gap

**Statement (design theorem).** *For any principal P and any legal order J,
no function of P's cryptographic liveness signals entails P's life-status
under J. Life-status transitions are institutional rulings, not
computable derivations. A protocol that substitutes signals for rulings
fails in one of two predictable modes: wrongful succession of a living
principal, or indefinite retention by a dead one.*

**Proof sketch.**
1. Legal validity is an institutional property: a life-status change is
   valid under J only through acts of institutions J recognizes (courts,
   registrars) - acts that carry jurisdiction, standing, process, and
   appeal. These are social facts, not observations.
2. Suppose a rule R derives life-status from signals - e.g. "no heartbeat
   for N blocks implies departed." Two failure modes follow:
   (a) *silence gaming* - a living P with dormant or automated keys
   ("undead keys", GA-13) is declared departed and wrongfully succeeded;
   (b) *activity gaming* - a departed P's automation keeps signing, and R
   never triggers, freezing the estate.
3. The two modes are duals; any signal threshold trades one for the other
   and both are exploitable. Hence R cannot be lawful, and the protocol
   must anchor life-status in rulings - its job is to make rulings
   consumable by cryptography (Pillar II), never to synthesize rulings
   from signals. ∎ (informal)

**Corollaries.**
- Dead-hand clauses that bind a successor far beyond the principal's
  departure are dead-hand overreach (GA-12) and must be bounded.
- Every "dead man's switch" in current production software is an instance
  of mode (a) waiting for its first wrongful succession.

**Status.** The theorem is enforced structurally in the reference
implementation: the `RulingOracle` has no signal-accepting constructor, and
`derive_life_status()` always raises `LifeGapError`. The TLA+ spec
`specs/LivenessGap.tla` demonstrates the gap as a one-step-reachable state
that TLC falsifies on demand.

**Real-world anchor.** The friction between estate law and automated
custody (smart-contract wills, dead-man switches, incapacity adjudication)
is where this theorem is already being learned the hard way - at personal
scale, one estate at a time. Personal-scale failure is the small-scale
version of the same design error: substituting a signal for a ruling.

## 5. Protocol design

The handover machine (implemented in `succession/succession.py`):

```
SEALED --arm--> ARMED --challenge--> DISPUTED --resolve--> ARMED | REVERTED
ARMED --ceremony--> CEREMONY --effect--> EFFECTED
ARMED/CEREMONY --decline--> DECLINED (GA-05)
emergency overlay with mandatory sunset (GA-09/GA-10)
```

- **arm** - publishes the succession notice: quorum root, succession-key
  commitment, pinned register digest (GA-20), legal baseline (GA-17).
  Threshold guardian signatures required (GA-07).
- **challenge window** - a mitigated period in which registered standing
  parties may file disputes (GA-01) in one pinned venue (GA-02) with bonds
  and multi-source evidence (GA-21).
- **ceremony** - threshold Shamir shares reconstruct the epoch succession
  key against its published commitment. Symmetric capacity re-attestation
  of the principal is enforced (GA-15).
- **effect** - requires a court ruling (never a signal - Theorem 1, GA-13),
  a human warrant where statute demands one (GA-03), a signed
  comprehension attestation (GA-04), recognized successor personhood
  (GA-16), bounded warrants (GA-12), and two independent evidence sources.
- **succession log** - hash-chained, append-only; every event is auditable
  and any silent rewrite of history is detectable.

## 6. The judicial layer

Four pillars (see `docs/04-judicial-architecture.md` for the mapping to
gray areas): standing registry, ruling oracle, adversarial court process,
emergency veto with sunset. The principle throughout: **the chain gives
rulings integrity and memory; courts keep legitimacy.** No code path in
this repo produces a lawful status from cryptographic observation.

## 7. The Gray Area Register

22 gray areas, each a documented way succession regimes fail, each with an
honest defense status: **18 blocked, 3 mitigated, 1 acknowledged open**
(GA-11, the regress). The register is data (`registry/gray_areas.json`), a
generated document (`docs/GRAY_AREA_REGISTER.md`), and protocol state: the
engine pins its digest at arming time and refuses to proceed if it changed.

The project dogfoods its own rules: silent rewrites of the register are a
registered gray area (GA-20) - applied to the register itself.

## 8. Threat model

Adversaries: the incumbent principal (self-dealing), the successor
(capture, GA-18), guardians (sub-threshold collusion), outsiders
(preemptive seizure GA-09, jurisdiction shopping GA-02, evidence poisoning
GA-21), institutions themselves (emergency abuse GA-10, register capture
GA-20, institutional collapse GA-19), and time (doctrine drift GA-17).

Out of scope: breaking the underlying cryptography; physical coercion of
every guardian; the collapse of all anchoring institutions simultaneously
(GA-19, acknowledged).

## 9. Non-goals

- No attempt to define machine consciousness or personhood in general -
  only the narrow recognition question for a specific successor in a
  specific jurisdiction.
- No "AI safety" claims: this protocol governs *transfer of authority*, it
  does not make successors aligned.
- No production cryptography in this repo (the pure-Python Ed25519 is a
  teaching reference; see the module docstring).

## 10. Governance of this project itself

The repository practices the protocol it proposes: the register is
versioned, its digest is pinned by consumers, and changes to founding
documents require an explicit, logged diff. A project about lawful
succession that rewrites its own rules in the dark would be a self-refuting
artifact.

## 11. Lineage

The Succession sits in a lineage of named, single-idea initiatives that
each reframed a problem space: **No More Ransom** (industry coalition
against ransomware), **BeyondCorp** (zero trust as architecture, not
perimeter), **CHERI** (memory safety as hardware capability), **Thinkst
Canary** (detection as deception economics), **Hack the Pentagon** (state
engagement with attackers). Each began as a document and a small artifact.
This one begins the same way.

## 12. Track A / Track B

- **Track A (theory)** - this whitepaper, the register, the theorem
  discussion; publishable as-is, zero budget.
- **Track B (engineering)** - the reference implementation, TLA+ specs
  (model-checked), and testnet-only contracts; zero budget.

See `ROADMAP.md` for the milestone plan and the ₨0 execution path.

---

*Colophon: drafted as a founding document by the The Succession founding
circle. Companion artifacts: reference implementation (`succession/`),
formal specs (`specs/`), judicial contracts (`contracts/`), register
(`registry/`).*
