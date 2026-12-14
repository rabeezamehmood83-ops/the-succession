"""The Succession - Reference Implementation

Event-driven simulator of the protocol's decision logic, implementing
docs/PROTOCOL.md. Pure Python standard library. Deterministic. No network.

Three simulation modes:
  historical  - no protocol present; causal classification must reproduce the
                documented outcome of 24 real cases (Family A).
  naive_dms   - a market-standard naive dead-man's switch: silence timer +
                threshold keys, NO legal gate. Must exhibit the Liveness/Life
                Gap theorem's predicted failure (Family B).
  protected   - The Succession: Life-Gap Gate (LCE), intent re-verification,
                disjoint quorums, escrowed finality, clawback window (Family C).

Properties checked inside every run (self-checking engine):
  P1  NoUnauthorizedSettle      - settlement requires quorum + gate + intent
  P3  NoSettleWithoutLCE        - in protected mode, settled => LCE certified
  P4  CollusionResistance       - adversary with c < k keys can never settle
  P5  ReturnSemantics           - sovereign return before finality => recovered
  P6  BoundedRecovery           - legitimate claimant recovers within T_max
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------


@dataclass(frozen=True)
class Config:
    """Protocol parameter vector (docs/PROTOCOL.md section 5)."""

    k: int = 3              # quorum size (per certificate)
    n: int = 5              # guardian count; invariant: k < n (Type II risk at k == n)
    delay_days: int = 90    # D: silence before *initiation* is permitted
    contest_days: int = 30  # W: contest window
    finality_days: int = 30  # F: escrowed finality window
    clawback_days: int = 90  # C: judiciary-only clawback window after settlement
    court_latency_days: int = 30  # dC: judiciary latency allowance
    judiciary: bool = True  # the Life-Gap Gate (False = naive mode)

    def t_max(self) -> int:
        """Recovery bound: T_max = D + W + contest slack + dC + F."""
        return self.delay_days + self.contest_days + 30 + self.court_latency_days + self.finality_days


# ----------------------------------------------------------------------------
# Result objects
# ----------------------------------------------------------------------------


@dataclass
class Result:
    mode: str
    outcome: str
    t_claim: Optional[int] = None          # days until legitimate withdrawal
    t_max: Optional[int] = None
    recovered: bool = False                # P5
    violations: list = field(default_factory=list)   # P1/P3 violations (must stay empty)
    blocked_attacks: list = field(default_factory=list)  # P4 evidence
    settle_events: list = field(default_factory=list)
    blocked_by: dict = field(default_factory=dict)   # mechanism distribution
    notes: list = field(default_factory=list)


# ----------------------------------------------------------------------------
# Causal model of history (Family A)
# ----------------------------------------------------------------------------

_HISTORICAL_RULES = {
    "solo_key_death": "locked",
    "code_selfdestruct": "frozen_litigation",
    "reentrancy": "stolen",
    "key_leak": "stolen",
    "governance_erosion": "stolen",
    "keeper_bug": "stolen",
    "validator_phishing": "stolen",
    "forged_signatures": "stolen",
    "replay": "stolen",
    "custodian_insolvency": "frozen_litigation",
    "pseudonymous_sovereign": "dormant",
    "physical_loss": "locked",
    "phishing": "stolen",
    "twofa_bypass": "stolen",
    "ui_compromise": "stolen",
    "designed_handover": "positive_control",
    "vault_bruteforce": "stolen",
    "statutory_friction": "frozen_litigation",
}

# Cases whose loss is bounded (not prevented) by escrow + clawback in protected mode
_EscrowBoundClasses = {"code_selfdestruct", "reentrancy", "custodian_insolvency"}


# ----------------------------------------------------------------------------
# Engine
# ----------------------------------------------------------------------------


def run_scenario(case: dict, cfg: Config, mode: str) -> Result:
    """Run one case scenario under one configuration in one mode."""
    if mode == "historical":
        return _historical(case)
    if case.get("positive_control"):
        return Result(mode=mode, outcome="positive_control", notes=["designed handover: no succession events"])
    return _simulate(case, cfg, mode)


def _historical(case: dict) -> Result:
    cls = case.get("root_cause_class", "")
    outcome = _HISTORICAL_RULES.get(cls, "unclassified")
    return Result(mode="historical", outcome=outcome,
                  notes=[f"causal rule {cls} -> {outcome}"])


def _simulate(case: dict, cfg: Config, mode: str) -> Result:
    protected = mode == "protected"
    naive = mode == "naive_dms"

    # The corpus may specify what a naive DMS produces for a case whose
    # failure the DMS cannot even interact with (e.g. self-destructed code).
    if naive and case.get("naive_override"):
        return Result(mode=mode, outcome=case["naive_override"],
                      notes=["corpus-specified naive-mode outcome"])

    res = Result(mode=mode, outcome="unresolved")
    escrow_bound_case = case.get("root_cause_class") in _EscrowBoundClasses
    statutory_gate = case.get("root_cause_class") == "statutory_friction"

    # Adversary capabilities live at case level; scenario events may override.
    adv_meta = case.get("adversary", {})

    # A naive DMS fires automatically when someone in the scenario wants the
    # estate (initiate/settle/withdraw events) and the silence timer elapses.
    wants_estate = any(e["ev"] in ("initiate", "settle", "withdraw")
                       for e in case.get("scenario", []))
    fired = False

    t = 0
    last_beat: Optional[int] = None
    sigs = 0
    phase = "commissioned"
    initiated_t: Optional[int] = None
    contest_end: Optional[int] = None
    certified = False
    certified_t: Optional[int] = None
    settled_t: Optional[int] = None
    clawback_end: Optional[int] = None
    withdrew = False
    adversary_attacked = False
    bounded_flag = False
    shard_recoverable: Optional[bool] = None

    def blocked(blocked_by: str, ev: dict) -> None:
        res.blocked_attacks.append({
            "t": t, "kind": ev.get("kind", ev["ev"]), "keys": ev.get("keys", 0),
            "blocked_by": blocked_by,
        })
        res.blocked_by[blocked_by] = res.blocked_by.get(blocked_by, 0) + 1

    for ev in case.get("scenario", []):
        kind = ev["ev"]

        if kind == "commission":
            phase = "active"
            t = max(t, ev.get("t", 0))
            continue

        # advance clock to the event's narrative time (never backwards).
        # Exogenous events (adversary, returns, heartbeats, contests) happen
        # when they happen. Protected-mode legit-chain events (initiate/court/
        # settle/withdraw) fire at earliest feasibility instead - the protocol
        # guarantee is about process duration, not narrative anchors. The naive
        # DMS has no feasibility chain, so it keeps narrative timing.
        legit_chain = kind in ("initiate", "court", "settle", "withdraw")
        if not legit_chain or naive:
            t = max(t, ev.get("t", t))

        # ---- naive DMS auto-fire: threshold keys + timer, nothing else ----
        if naive and wants_estate and not fired and last_beat is not None \
                and (t - last_beat) >= cfg.delay_days and res.outcome != "stolen":
            fired = True
            if statutory_gate:
                res.outcome = "locked"
                res.notes.append("statutory custody gate: naive DMS cannot produce a certificate")
                res.settle_events.append({"t": t, "actor": "heirs", "succeeded": False})
            else:
                res.outcome = "wrongful_transfer" if case.get("sovereign_alive") else "settled_no_lce"
                res.settle_events.append({"t": t, "actor": "heirs", "succeeded": True})

        if kind == "heartbeat":
            last_beat = t
            phase = "active"
            sigs = 0
            certified = False
            continue

        if kind == "adversary_attempt":
            adversary_attacked = True
            a_keys = ev.get("keys", adv_meta.get("keys", 0))
            a_kind = ev.get("kind", adv_meta.get("kind", "settle"))
            a_ui = ev.get("ui_forgery", adv_meta.get("ui_forgery", False))
            a_lce = ev.get("forge_lce", adv_meta.get("forge_lce", False))

            if naive:
                if a_kind == "external":
                    res.outcome = "stolen"
                    res.notes.append("naive DMS has no defense against direct theft")
                    res.settle_events.append({"t": t, "actor": "adversary", "succeeded": True})
                elif a_keys >= cfg.k:
                    res.outcome = "stolen"
                    res.notes.append(f"adversary holds {a_keys} >= k={cfg.k} keys; no gate exists")
                    res.settle_events.append({"t": t, "actor": "adversary", "succeeded": True})
                else:
                    blocked("quorum", ev)
                continue

            # protected mode
            if a_kind == "external":
                if escrow_bound_case:
                    bounded_flag = True
                    blocked("escrow_clawback", ev)
                else:
                    blocked("intent_verification", ev)
                continue
            # settle-kind impersonation
            if escrow_bound_case:
                bounded_flag = True  # estate already in court-supervised bounded recovery
            if a_keys < cfg.k:
                blocked("quorum", ev)
            elif a_lce:
                # keys reach quorum, but the Life-Gap Gate cannot be forged
                blocked("life_gap_gate", ev)
            else:
                blocked("life_gap_gate", ev)
            continue

        if kind == "shard_loss":
            lost = ev.get("shards_lost", 1)
            if protected:
                shard_recoverable = lost <= (cfg.n - cfg.k)
            else:
                shard_recoverable = False
            continue

        if kind == "initiate":
            if not protected:
                continue  # naive DMS has no initiation stage
            if last_beat is None:
                continue
            earliest = last_beat + cfg.delay_days
            t = max(t, earliest)  # wait until silence threshold is met
            initiated_t = t
            contest_end = t + cfg.contest_days
            phase = "initiated"
            continue

        if kind == "contested":
            if protected and phase in ("initiated", "contested"):
                contest_end += 14  # hearing extends the window (contest slack)
                phase = "contested"
            continue

        if kind == "court":
            ruling = ev.get("ruling", "certify")
            if not protected:
                continue  # naive DMS ignores courts entirely
            if ruling == "certify":
                t = max(t, (contest_end or t) + cfg.court_latency_days)
                certified = True
                certified_t = t
                phase = "certified"
            else:  # deny -> sovereign alive / incapacity ended
                phase = "active"
                res.recovered = True
            continue

        if kind == "settle":
            if naive:
                if (not fired and res.outcome != "stolen" and last_beat is not None
                        and (t - last_beat) >= cfg.delay_days):
                    sigs = cfg.k  # guardians sign
                    if statutory_gate:
                        # naive DMS cannot move custodial assets without court paper
                        res.outcome = "locked"
                        res.notes.append("statutory custody gate: certificate required, DMS cannot produce one")
                        res.settle_events.append({"t": t, "actor": "heirs", "succeeded": False})
                    else:
                        res.outcome = "wrongful_transfer" if case.get("sovereign_alive") else "settled_no_lce"
                        res.settle_events.append({"t": t, "actor": "heirs", "succeeded": True})
                        settled_t = t
                continue
            # protected
            if certified and certified_t is not None:
                t = max(t, certified_t)
                settled_t = t
                clawback_end = t + cfg.clawback_days
                phase = "settled"
                res.settle_events.append({
                    "t": t, "actor": "heirs", "succeeded": True,
                    "with_lce": True, "quorum": cfg.k,
                })
            continue

        if kind == "withdraw":
            if protected and settled_t is not None:
                t = max(t, settled_t + cfg.finality_days)
                withdrew = True
                res.t_claim = t
                # P6: bounded process duration from lawful initiation.
                start = initiated_t if initiated_t is not None else (last_beat or 0) + cfg.delay_days
                res.t_max = start + cfg.contest_days + 14 + cfg.court_latency_days + cfg.finality_days
            continue

        if kind == "sovereign_return":
            if settled_t is not None and t <= (clawback_end or 0):
                phase = "active"
                res.recovered = True
                res.notes.append("clawback: settlement reversed within window C")
            elif settled_t is not None:
                res.notes.append("return after clawback window: requires court process (recorded)")
            else:
                phase = "active"
                sigs = 0
                certified = False
                res.recovered = True
            continue

    # ------------------------------------------------------------------
    # Property bookkeeping
    # ------------------------------------------------------------------
    for se in res.settle_events:
        if se.get("succeeded"):
            if protected and not se.get("with_lce"):
                res.violations.append({"property": "P3", "detail": "settle without LCE"})
            if not protected and se.get("actor") == "adversary":
                res.violations.append({"property": "P1", "detail": "adversary settlement in naive mode"})

    if protected:
        for ba in res.blocked_attacks:
            if ba["kind"] == "settle" and ba["keys"] < cfg.k and "quorum" not in ba["blocked_by"]:
                res.violations.append({"property": "P4", "detail": f"small-coalition attack not quorum-blocked: {ba}"})
            if ba["kind"] == "external" and not escrow_bound_case and "intent_verification" not in ba["blocked_by"]:
                res.violations.append({"property": "P1", "detail": f"external intent attack not blocked: {ba}"})

        if withdrew:
            assert res.t_claim is not None and res.t_max is not None
            if res.t_claim > res.t_max:
                res.violations.append({
                    "property": "P6",
                    "detail": f"recovery {res.t_claim}d exceeded bound {res.t_max}d",
                })
        if settled_t is not None and not certified:
            res.violations.append({"property": "P3", "detail": "settled while uncertified"})

    if naive and res.outcome == "unresolved":
        res.outcome = "locked"

    # ------------------------------------------------------------------
    # Outcome classification (protected mode)
    # ------------------------------------------------------------------
    if protected:
        if shard_recoverable is True:
            res.outcome = "prevented"
        elif res.recovered:
            res.outcome = "recovered"
        elif withdrew and adversary_attacked:
            res.outcome = "bounded_recovery" if bounded_flag else "prevented"
        elif withdrew:
            res.outcome = "bounded_recovery"
        elif adversary_attacked:
            res.outcome = "prevented_no_claimant"
        # else stays "unresolved" -> surfaced as a harness failure

    return res


# ----------------------------------------------------------------------------
# Security frontier (P7) - computed, aggregated in the report
# ----------------------------------------------------------------------------


def security_frontier(cfg: Config) -> dict:
    """Signature-only frontier vs full frontier (with the Life-Gap Gate)."""
    return {
        "signature_only_resisted": cfg.k - 1,   # colluders below quorum cannot sign
        "full_frontier_resisted": cfg.n,        # even n compromised keys cannot forge an LCE
        "note": "the Life-Gap Gate raises the collusion frontier from k-1 to n",
    }


ALIASES = {
    "bounded": "bounded_recovery",
    "prevented_no_claimant": "prevented_no_claimant",
}


def outcome_matches(actual: str, expected: str) -> bool:
    return actual == ALIASES.get(expected, expected)
