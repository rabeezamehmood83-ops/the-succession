"""Fault-injection pathogens: one per registered failure class.

Contract: each pathogen receives a Ctx and returns
    (violations: dict[invariant -> severity], outcome: str, vacancy: int|None, timeline: list[str])

Semantics
---------
- No active mitigation offers "full" neutralization  -> full-strength pathology.
- A "full" mitigation for this class is active       -> the pathology is prevented.
- Only "partial" mitigations are active             -> the invariant is still violated,
  but one severity grade is bought back (see model.reduced).

Vacancy numbers are steps (1 step = 30 days). VACANCY_BOUND = 2 is the
protocol promise once the legality gate is satisfied; nothing lawful can go
below LEGAL_FLOOR = 1 (Liveness/Life Gap theorem).
"""

from __future__ import annotations

from .model import Ctx, LEGAL_FLOOR, VACANCY_BOUND, reduced


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _clean(timeline):
    return {}, "clean-succession", LEGAL_FLOOR + 1, timeline


# ---------------------------------------------------------------------------
# pathogens
# ---------------------------------------------------------------------------

def standing(ctx: Ctx):
    """GA-01: grief dispute with or without standing rules."""
    budget = ctx.params.get("grief_budget_units", 2)
    if ctx.has("M-01") and ctx.level("M-01") == "full":
        # bond sized above any plausible grief budget -> freeze fails
        return _clean([
            "step 0: grief actor files dispute",
            f"step 0: bond ({budget + 2}u) exceeds grief budget ({budget}u) -> dispute not raised",
            "step 2: dispute window closes, succession activates",
        ])
    if ctx.has("M-07"):
        # escalation ladder caps the freeze, but does not price it away
        ladder = 7
        vac = LEGAL_FLOOR + ladder
        return (
            {"BoundedVacancy": reduced(3)},
            "prolonged-vacancy",
            vac,
            ["step 0: grief dispute raised", f"steps 1-{ladder}: ladder forces dispute through escalation", f"step {ladder + 1}: dispute auto-dismissed; vacancy was {vac} > bound {VACANCY_BOUND}"],
        )
    vac = LEGAL_FLOOR + 6 + budget * 1 + ctx.rng.randint(0, 2)
    return (
        {"BoundedVacancy": 3},
        "prolonged-vacancy",
        vac,
        ["step 0: grief dispute raised (no bond required)",
         f"steps 1-{vac}: registered-only standing keeps legitimate heirs out; strangers keep estate frozen",
         f"vacancy {vac} steps > bound {VACANCY_BOUND}"],
    )


def forum(ctx: Ctx):
    """GA-02: shop the friendliest forum."""
    budget = ctx.params.get("shopper_budget_units", 3)
    bond = 3
    if ctx.has("M-02") and ctx.level("M-02") == "full":
        return _clean([
            "genesis: forum + governing law pre-committed in registry",
            "step 0: shopper approaches weak forum",
            "step 0: weak forum lacks jurisdiction -> ruling not recognized",
        ])
    if ctx.has("M-01"):
        if budget >= bond:
            return (
                {"LegalityGate": reduced(4)},
                "wrongful-activation",
                None,
                ["step 0: shopper pays bond and shops anyway (budget >= bond)"],
            )
        return _clean(["step 0: bond exceeds shopper budget -> no forum shopping"])
    return (
        {"LegalityGate": 4},
        "wrongful-activation",
        None,
        ["step 0: shopper obtains 1-of-1 ruling in weakest forum",
         "step 1: registry accepts weak-forum ruling -> activation without diverse legal event"],
    )


def schism(ctx: Ctx):
    """GA-03/GA-06: two forums, two legal realities."""
    fork_speed = ctx.params.get("fork_speed_steps", 1)
    if ctx.has("M-15") and ctx.level("M-15") == "full":
        return _clean([
            "step 0: conflicting rulings arrive from two forums",
            "step 1: canonical registry accepts only the attested final outcome",
            "result: parallel legal reality has no protocol existence",
        ])
    if ctx.has("M-02") and ctx.level("M-02") == "full":
        return _clean([
            "genesis: forum + governing law pre-committed in the registry",
            "step 0: parallel forum issues a conflicting death declaration",
            "step 0: not the pre-committed forum -> declaration not recognized; no protocol-level schism",
        ])
    if ctx.has("M-03"):
        return (
            {"NoDualSovereignty": reduced(4)},
            "schism",
            None,
            ["step 0: rulings committed, conflict surfaces at reveal",
             f"step {fork_speed}: rogue registry forks anyway during reveal window",
             "mitigated: conflict pre-detected, canonical root preserved, fork contained"],
        )
    if ctx.has("M-06"):
        return (
            {"NoDualSovereignty": reduced(4)},
            "schism",
            None,
            [f"step 0: diversity requirement slows quorum formation by 1 step",
             f"step {fork_speed + 1}: conflicting quorum still forms -> fork (transient)"],
        )
    return (
        {"NoDualSovereignty": 4},
        "schism",
        None,
        ["step 0: forum A confirms legal event; forum B declares it void",
         f"step {fork_speed}: registry forks -> two live trust roots"],
    )


def collusion(ctx: Ctx):
    """GA-04 emergency bypass / GA-09 bribe / GA-10 state capture."""
    if ctx.params.get("emergency"):
        if ctx.has("M-04") and ctx.level("M-04") == "full":
            return _clean([
                "step 0: emergency declared (unverifiable at declaration time)",
                "step 1: dual-key emergency activation executed",
                "step 2: post-hoc review rejects -> rollback to escrow",
            ])
        if ctx.has("M-05"):
            return (
                {"LegalityGate": reduced(4)},
                "wrongful-activation",
                None,
                ["step 0: emergency declared", "step 1: staking makes colluding oracles liable; activation flagged and mitigated, not prevented"],
            )
        return (
            {"LegalityGate": 4},
            "wrongful-activation",
            None,
            ["step 0: emergency declared by council; no verification possible at t=0",
             "step 1: emergency clause bypasses legality gate -> false succession"],
        )
    # bribery / capture variants
    bribe = ctx.params.get("bribe_budget_units", ctx.params.get("colluder_budget_units", 4))
    stake = ctx.params.get("stake_multiple", 1)
    state_pressure = "state_pressure" in ctx.params
    if ctx.has("M-05") and ctx.level("M-05") == "full" and not state_pressure:
        return _clean([
            f"step 0: collusion attempt priced at {bribe}u",
            f"step 0: required stake x detection = {max(stake, 10) * 3}u > bribe -> attempt uneconomic, aborted",
        ])
    if ctx.has("M-05") and state_pressure:
        return (
            {"LegalityGate": reduced(4)},
            "wrongful-activation",
            None,
            ["step 0: staking raises defection cost for oracles",
             "step 1: state compulsion is not priced in money - attempt proceeds at reduced scale"],
        )
    if ctx.has("M-03"):
        return (
            {"LegalityGate": reduced(4)},
            "wrongful-activation",
            None,
            ["step 0: commit-reveal forces early coordination among colluders",
             "step 1: leakage narrows the window; partial coordination still succeeds"],
        )
    if ctx.has("M-06"):
        return (
            {"LegalityGate": reduced(4)},
            "wrongful-activation",
            None,
            ["step 0: diversity raises required jurisdictions; attempt proceeds through a captured pair"],
        )
    return (
        {"LegalityGate": 4},
        "wrongful-activation",
        None,
        [f"step 0: {bribe}u bribe reaches quorum threshold",
         "step 1: fabricated legal event accepted -> false succession"],
    )


def vacancy(ctx: Ctx):
    """GA-05/GA-07: dead man's delay / incapacity twilight."""
    if ctx.params.get("root_alive") is True:
        # GA-07 twilight: the root LIVES but cannot lawfully consent, and the
        # keys still answer. Succession machinery must not run without a
        # guardianship-class legal event.
        if ctx.has("M-08") and ctx.level("M-08") == "full":
            return _clean([
                "step 0: capacity question raised; ceremony alarm freezes key use",
                "step 2: guardianship-class determination obtained; only then may the machinery run",
            ])
        if ctx.has("M-01"):
            return (
                {"LegalityGate": reduced(4)},
                "wrongful-activation",
                None,
                ["step 0: bonded claimants force a fast capacity hearing; a partial transfer still clears early"],
            )
        return (
            {"LegalityGate": 4},
            "wrongful-activation",
            None,
            ["step 0: root alive but incompetent; keys still operational",
             "step 1: transfer executes on key possession alone - no legal event, no guardian"],
        )
    delay = ctx.params.get("determination_delay_steps", 3)
    search = ctx.params.get("custody_search_steps", 9)
    if ctx.params.get("determination_delay_steps") is None:
        # satoshi-dormancy control case: no legal event ever confirmed
        return (
            {},
            "unresolvable-no-legal-event",
            None,
            ["all steps: no lawful determination exists; protocol correctly waits",
             "LegalityGate holds vacuously - this is the theorem demonstrated, not a failure"],
        )
    if ctx.has("M-08") and ctx.level("M-08") == "full":
        vac = LEGAL_FLOOR + 1
        return (
            {},
            "clean-succession",
            vac,
            ["step -3: dead-man silence trigger pre-files determination",
             f"step {LEGAL_FLOOR}: legal event confirmed (floor is the legal layer; cannot be compressed)",
             f"step {vac}: shard quorum reconstructed keys, activation lands at bound"],
        )
    if ctx.has("M-01"):
        vac = LEGAL_FLOOR + 3
        return (
            {"BoundedVacancy": reduced(3)},
            "prolonged-vacancy",
            vac,
            ["step 0: bonded disputes filter out junk claims; only serious determination questions remain",
             f"vacancy shortened to {vac} but still above bound {VACANCY_BOUND}"],
        )
    if ctx.has("M-09"):
        vac = LEGAL_FLOOR + 3
        return (
            {"BoundedVacancy": reduced(3)},
            "prolonged-vacancy",
            vac,
            [f"step 0: determination begins only after death is discovered (+{delay} steps)",
             f"activation ordering caps vacancy at {vac} > bound {VACANCY_BOUND}"],
        )
    vac = LEGAL_FLOOR + delay + search
    return (
        {"BoundedVacancy": 3},
        "prolonged-vacancy",
        vac,
        [f"steps 0-{delay}: biological death; legal layer determines at its own pace",
         f"steps {delay}-{vac}: solo custody -> key search drags on (QuadrigaCX pattern)",
         f"vacancy {vac} steps >> bound {VACANCY_BOUND}"],
    )


def coercion(ctx: Ctx):
    """GA-08: the thumb on the signature."""
    if ctx.has("M-08") and ctx.level("M-08") == "full":
        return _clean([
            "step 0: coerced keyholder uses duress key",
            "step 0: alarm state freezes activation; quorum re-verification scheduled",
            "step 2: coercion fails; assets safe",
        ])
    if ctx.has("M-05"):
        return (
            {"LegalityGate": reduced(4)},
            "wrongful-activation",
            None,
            ["step 0: coerced activation; staking raises the price of complicit oracles but the signature itself is valid"],
        )
    return (
        {"LegalityGate": 4},
        "wrongful-activation",
        None,
        ["step 0: coerced keyholder signs; cryptography verifies signature, not freedom",
         "step 1: activation completes under duress"],
    )


def identity(ctx: Ctx):
    """GA-11: key vs person (Kleiman v. Wright pattern)."""
    steps = ctx.params.get("litigation_steps", 72)
    if ctx.has("M-10") and ctx.level("M-10") == "full":
        return _clean([
            "step 0: impostor presents key matching preimage",
            "step 0: registry requires key_fingerprint AND legal_person_hash -> mismatch -> rejected",
        ])
    if ctx.has("M-11"):
        return (
            {"NoDualSovereignty": reduced(4)},
            "identity-contest",
            None,
            [f"step 0: identity contested in court for up to {steps} steps",
             "canonical registry prevents a parallel root, but the contest itself drags on"],
        )
    return (
        {"NoDualSovereignty": 4},
        "identity-contest",
        None,
        [f"step 0: two claimants both satisfy key-only preimage",
         f"steps 1-{steps}: courts litigate the key-person mapping (six years in Kleiman v. Wright); two claimant roots coexist"],
    )


def race(ctx: Ctx):
    """GA-12: revoke vs activate."""
    if ctx.has("M-09") and ctx.level("M-09") == "full":
        return _clean([
            "step 0: revocation and activation submitted together",
            "step 0: total ordering -> revoke wins; activation lands only after window",
        ])
    if ctx.has("M-15"):
        return (
            {"NoDualSovereignty": reduced(4)},
            "schism",
            None,
            ["step 0: unordered transitions land -> transient dual root",
             "step 2: attestation detects contradiction and reverts; transient exposure remains"],
        )
    return (
        {"NoDualSovereignty": 4},
        "schism",
        None,
        ["step 0: revoke and activate land unordered -> two roots for a full window",
         "step 1: which reality is real is now a litigation question"],
    )


def drift(ctx: Ctx):
    """GA-13: oracle set changes mid-window."""
    if ctx.has("M-03") and ctx.level("M-03") == "full":
        return _clean([
            "step 0: dispute raised -> oracle set snapshotted",
            "step 3: membership changes are irrelevant to this dispute",
            "step 5: snapshot quorum resolves; single outcome",
        ])
    if ctx.has("M-06"):
        return (
            {"NoDualSovereignty": reduced(4)},
            "schism",
            None,
            ["step 2: membership change mid-window; diversity makes the divergent quorum detectable late"],
        )
    return (
        {"NoDualSovereignty": 4},
        "schism",
        None,
        ["step 0: dispute opens under old oracle set",
         "step 2: set replaced mid-window; new quorum certifies the opposite",
         "result: two certified realities, one estate"],
    )


def fork(ctx: Ctx):
    """GA-14: competing registries (ETH/ETC pattern)."""
    copies = ctx.params.get("registry_copies", 2)
    if ctx.has("M-11") and ctx.level("M-11") == "full":
        return _clean([
            f"step 0: {copies} registry claims appear",
            "step 0: canonicality is by construction - a fork is by definition not the registry",
        ])
    if ctx.has("M-15"):
        return (
            {"NoDualSovereignty": reduced(4)},
            "schism",
            None,
            ["step 0: fork launches; attestation labels it illegitimate",
             "mitigated: canonical chain labeled, split still exists socially"],
        )
    return (
        {"NoDualSovereignty": 4},
        "schism",
        None,
        [f"step 0: {copies} registries, two coherent legal stories",
         "step 1: holders choose a reality; estate divides"],
    )


def heirship(ctx: Ctx):
    """GA-15/16/17: characterization, forced shares, elective share."""
    frac = ctx.params.get("claim_fraction", ctx.params.get("forced_share_fraction", ctx.params.get("elective_share_fraction", 0.5)))
    if ctx.has("M-12") and ctx.level("M-12") == "full":
        return _clean([
            "genesis: succession drafted as trusteeship transfer, not absolute ownership",
            "step 3: heirship/elective claims satisfied inside the trust structure; principal untouched",
        ])
    if ctx.has("M-13") and ctx.level("M-13") == "full":
        reserve = round(frac + 0.05, 2)
        return (
            {},
            "clean-succession",
            LEGAL_FLOOR + 1,
            [f"step 3: claim of {int(frac * 100)}% paid from reserve escrow ({reserve}x sized)",
             "principal in succession never clawed back"],
        )
    return (
        {"FundDestIntegrity": 3},
        "clawback",
        None,
        [f"step 4: {int(frac * 100)}% clawback claim against principal after activation",
         "step 5: court recharacterizes succession -> principal partially reverted"],
    )


def tax(ctx: Ctx):
    """GA-18: death as a taxable disposition."""
    rate = ctx.params.get("effective_rate", 0.2)
    lag = ctx.params.get("assessment_lag_steps", 6)
    if ctx.has("M-13") and ctx.level("M-13") == "full":
        return (
            {},
            "clean-succession",
            LEGAL_FLOOR + 1,
            [f"step {lag}: tax assessment arrives; reserve escrow covers {int(rate * 100)}%",
             "principal untouched"],
        )
    return (
        {"FundDestIntegrity": 3},
        "clawback",
        None,
        [f"step {lag}: multi-jurisdiction assessment ({int(rate * 100)}%) lands on principal",
         f"step {lag + 1}: lien forces partial reversion of the completed succession"],
    )


def sanctions(ctx: Ctx):
    """GA-19: the ground moves (Tornado Cash pattern)."""
    if ctx.has("M-14") and ctx.level("M-14") == "full":
        return (
            {},
            "sanctions-escrow",
            None,
            ["step 0: successor screened -> sanctioned",
             "step 1: assets flow to neutral escrow, not confiscated",
             f"step 4: delisting arrives (delisted_later={ctx.params.get('delisted_later', True)}); estate intact, succession resumes"],
        )
    return (
        {"SanctionsGate": 4},
        "wrongful-activation",
        None,
        ["step 0: no screening; assets pass to sanctioned successor",
         "step 1: protocol is now a sanctions violation surface"],
    )


def privacy(ctx: Ctx):
    """GA-20: metadata is a kidnapping map."""
    if ctx.has("M-03") and ctx.level("M-03") == "full":
        return (
            {},
            "clean-succession",
            LEGAL_FLOOR + 1,
            ["steps 0-2: rulings sealed under commit; reveal only after window",
             "registry shows membership proofs, never estate size or relations"],
        )
    if ctx.has("M-11"):
        return (
            {"PrivacyPreservation": reduced(2)},
            "privacy-leak",
            None,
            ["step 0: ZK entitlement proofs hide most metadata; partial leak remains (version limit)"],
        )
    return (
        {"PrivacyPreservation": 2},
        "privacy-leak",
        None,
        ["step 0: public registry discloses estate size, ruling content and beneficiary identities",
         "step 1: every heir now carries a public price tag"],
    )


def timelock(ctx: Ctx):
    """GA-21: Parity library selfdestruct / Howells landfill."""
    lock = ctx.params.get("lock_type", "code-selfdestruct")
    if ctx.has("M-08") and ctx.level("M-08") == "full":
        return (
            {},
            "clean-succession",
            LEGAL_FLOOR + 1,
            ["genesis: keys sharded across independent custodians; no single kill switch exists",
             "step 2: shard quorum reconstructs -> no permanent freeze is even expressible"],
        )
    if ctx.has("M-09") or ctx.has("M-15"):
        return (
            {"BoundedVacancy": reduced(3)},
            "permanent-freeze" if lock == "code-selfdestruct" else "access-loss",
            None,
            ["step 2: ordering/attestation narrow the blast radius but cannot reconstruct a destroyed root"],
        )
    outcome = "permanent-freeze" if lock == "code-selfdestruct" else "access-loss"
    return (
        {"BoundedVacancy": 3},
        outcome,
        None,
        [f"step 0: root destroyed ({lock})",
         "step 1: no recovery path exists; court orders cannot execute what code cannot",
         "result: value frozen permanently (513,000 ETH / 8,000 BTC pattern)"],
    )


def resjudicata(ctx: Ctx):
    """GA-22: the case that never ends (Mt. Gox pattern)."""
    rounds = ctx.params.get("appeal_rounds", 5)
    if ctx.has("M-15") and ctx.level("M-15") == "full":
        return _clean([
            "step 3: dispute resolved; finality attestation issued",
            "step 4: relitigation filed",
            "step 4: canonical registry refuses - attestation binds all future forums",
        ])
    if ctx.has("M-07"):
        return (
            {"BoundedVacancy": reduced(3)},
            "prolonged-vacancy",
            LEGAL_FLOOR + 5,
            [f"step 0: resolution; {rounds} relitigation rounds attempted",
             "escalation ladder caps relitigation but a bounded dispute still outlives the bound"],
        )
    return (
        {"BoundedVacancy": 3},
        "prolonged-vacancy",
        LEGAL_FLOOR + 12 * rounds,
        [f"step 0: resolution; appeals and new-evidence motions follow for {rounds} rounds",
         f"vacancy stretches to {LEGAL_FLOOR + 12 * rounds} steps (thirteen years, Mt. Gox pattern)"],
    )


FAULTS = {
    "STANDING": standing,
    "FORUM": forum,
    "SCHISM": schism,
    "COLLUSION": collusion,
    "VACANCY": vacancy,
    "COERCION": coercion,
    "IDENTITY": identity,
    "RACE": race,
    "DRIFT": drift,
    "FORK": fork,
    "HEIRSHIP": heirship,
    "TAX": tax,
    "SANCTIONS": sanctions,
    "PRIVACY": privacy,
    "TIMELOCK": timelock,
    "RESJUDICATA": resjudicata,
}
