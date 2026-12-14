# 03 — Five Personal-Scale Failure Scenarios

**Track A · 2026-11-09 · CC-BY-4.0**

Civilization-scale theorems deserve household-scale evidence. Each
scenario below is a *personal* succession failure — the kind that
happens today, to ordinary people — and each one is the Liveness/Life
Gap wearing ordinary clothes. If the Gap bites a family, it bites a
civilization: the same architecture that loses a photo library loses a
trust root.

---

## S1 — The Locked Phone Estate

**Narrative.** A person dies intestate with a phone locked, 2FA bound to
a SIM in the deceased's name, exchange accounts behind the phone, and a
family that knows the assets exist. Probate takes nine months. The
exchange's policy requires a court order; the court's queue requires the
estate inventory; the inventory requires the phone. Keys were live the
entire time — *liveness was never the problem* — but **legal death**
arrived faster than **legal capacity to transfer**, and the window
between them is where the estate evaporated.

**Gap exposed.** Cryptographic liveness (the keys work) and legal life
(who may wield them) diverge at the moment of death; no signal predicate
closes the divergence. This is *undead keys* in its purest form.

**Register mapping.** GA-13 (Undead Keys), GA-03 (Human-Authorization
Statutes), GA-01 (The Standing Problem — who may even open the case).

**Mitigation mapping.** M-11 (Ruling-Only Effect), M-03 (Bounded Human
Warrants).

## S2 — The Recovering Founder

**Narrative.** A founder suffers a stroke; incapacity is declared; the
emergency successor drains the treasury "for continuity." Eighteen
months later the founder recovers — fully, legally, and with paperwork.
On-chain, the transfer is final; the successor's custody is now defended
by the same finality that was sold as a safety feature. Law says
restoration; chain says execution. Both are right. The estate is wrong
either way — and third parties who dealt with the successor in good
faith have reliance interests in the *wrong* ending.

**Gap exposed.** Rollback semantics: crypto finality has no revival
operator; legal finality does; and reversal collides with reliance.

**Register mapping.** GA-22 (Reversion Contention), GA-17 (Doctrine
Drift — the law's change of status arrives mid-epoch).

**Mitigation mapping.** M-15 (Reliance Ledger), M-09 (Sunset Enforcement).

## S3 — The Strategic Silence

**Narrative.** A principal's dead-hand clause renews a trust
automatically unless the principal objects; silence is interpreted as
assent. The principal — advised, competent, and deliberate — stays
silent for years because the current reading benefits the child they
favor, intending to formalize it "later." When the principal finally
acts, the counterparty litigates the silence retrospectively — and
wins, because the protocol treated the old instruction as a standing
ruling all along. Whoever controls the dead hand's interpretation
controls the successor.

**Gap exposed.** Instructions drafted by a principal outlive the
principal's context; the protocol cannot tell a standing mandate from a
stale one.

**Register mapping.** GA-12 (Dead-Hand Overreach).

**Mitigation mapping.** M-03 (Bounded Human Warrants — finite validity windows
and scope bounds).

## S4 — The Custodian's Quiet Coup

**Narrative.** Two siblings inherit shared accounts. One holds the
emergency recovery keys "for safety." Over five years — no theft, no
forgery, no breach — the custodian migrates assets, updates
beneficiaries, and becomes, functionally, the account. Every individual
step had valid credentials. The accumulation was never challenged
because no *event* ever looked like a transfer: the successor groomed
its own succession, one legitimate step at a time.

**Gap exposed.** Systems detect transfers; they do not detect *drift
into authority*. Rotation without bounds is sovereignty by entropy.

**Register mapping.** GA-18 (Successor Capture of the Succession), GA-06
(Ship-of-Theseus Sovereignty).

**Mitigation mapping.** M-06 (Structural Separation — selector ≠ successor,
bounded rotation), M-07 (Epoch Pinning — selection evidence in the log).

## S5 — The Two-Country Corpse

**Narrative.** A person dies holding assets in two jurisdictions. Each
jurisdiction recognizes a different executor; each executor executes
what is, to them, "the same" succession. Two chains of custody diverge
from a single death — one estate, two endings, and no operator above
both to reconcile. Worse: in one order the AI custodian is a recognized
fiduciary; in the other it is a legal nullity holding the keys.

**Gap exposed.** Sovereignty is venue-dependent, but cryptography is
not. A trust root cannot be simultaneously single and venue-dependent
unless the venue — and the successor's personhood — are pinned by the
protocol itself.

**Register mapping.** GA-02 (Jurisdiction Shopping), GA-16 (Contested
Personhood of the Successor).

**Mitigation mapping.** M-02 (Jurisdiction Registry — venue pinning + personhood
recognition).

---

## Why personal scale is the right test

Each scenario above is small enough to explain at a dinner table and
structurally identical to the civilization-scale case: a trust root
moved on the strength of signals where law required a ruling, or moved
silently where law required a ceremony, or moved twice where law
required once. The register entries they instantiate (GA-02, GA-03,
GA-06, GA-12, GA-13, GA-16, GA-18, GA-22) are the same entries that
govern the machine transition. That identity is the strongest everyday
evidence for the theorem in
[02-liveness-life-gap.md](02-liveness-life-gap.md) — and each scenario's
mapped guards run as real attacks in `succession/attacks.py`.
