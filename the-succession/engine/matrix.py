"""The test matrix: 22 gray areas x variants x seeds, plus real-case replays."""

from __future__ import annotations

from .data import gray_areas, mitigations_by_id, cases_by_id
from .model import MitigationStack, SimResult
from .scenario import SEEDS, build_params, variants_for, REAL_SEED_SLOTS
from .pathogens import FAULTS


def _mitigation_levels(ga: dict, stack: MitigationStack) -> dict:
    """mitigation_id -> level for THIS gray area's failure class, restricted to mitigations
    active in the stack."""
    registry = mitigations_by_id()
    levels = {}
    for fid in ga["mitigations_applicable"]:
        if fid in stack.active_ids():
            neutralizes = registry[fid]["neutralizes"].get(ga["failure_class"])
            if neutralizes:
                levels[fid] = neutralizes
    return levels


def run_one(ga: dict, variant: str, mitigation_id: str | None, seed: int, slot: int,
            use_real: bool) -> SimResult:
    params, real_used, real_case = build_params(ga, seed, slot, use_real)
    if variant == "baseline":
        stack = MitigationStack()
    elif mitigation_id == "ALL":
        stack = MitigationStack.full_stack()
    else:
        stack = MitigationStack.from_ids([mitigation_id])
    ctx_mitigation_levels = {} if variant == "baseline" else _mitigation_levels(ga, stack)
    from .model import Ctx
    import random as _random
    ctx = Ctx(rng=_random.Random(seed), params=params,
              mitigation_levels=ctx_mitigation_levels, mitigation_stack=stack)
    pathogen = FAULTS[ga["failure_class"]]
    violations, outcome, vacancy, timeline = pathogen(ctx)
    return SimResult(
        gray_area=ga["id"], failure_class=ga["failure_class"], variant=variant,
        seed=seed, params=params, violations=violations, outcome=outcome,
        vacancy_steps=vacancy, timeline=timeline, real_calibration=real_used,
        real_case=real_case,
    )


def run_matrix() -> list[dict]:
    """Returns a list of test records:
    {kind, ga, variant, mitigation, seed, pass, note, result}
    """
    records = []
    for ga in gray_areas():
        baseline_sev = {}
        for variant, mitigation_id in variants_for(ga):
            for slot, seed in enumerate(SEEDS):
                use_real = slot < REAL_SEED_SLOTS
                res = run_one(ga, variant, mitigation_id, seed, slot, use_real)
                rec = _evaluate(ga, variant, mitigation_id, res, baseline_sev)
                records.append(rec)
    return records


def _evaluate(ga: dict, variant: str, mitigation_id: str | None, res: SimResult,
              baseline_sev: dict) -> dict:
    kind = ("baseline" if variant == "baseline"
            else "single-mitigation" if mitigation_id != "ALL" else "full-stack")
    ok, note = True, ""
    if kind == "baseline":
        key = res.seed
        want_inv = ga["expected_baseline_violation"]
        want_out = ga["expected_baseline_outcome"]
        ok = (want_inv in res.violations) and (res.outcome == want_out)
        note = ("" if ok else
                f"expected {want_inv}/{want_out}, got {list(res.violations)}/{res.outcome}")
        baseline_sev[key] = res.violations.get(want_inv, 0)
        extra = (" [real-data]" if res.real_calibration else "")
        note = f"gray area confirmed{extra}" if ok else note
    elif kind == "single-mitigation":
        fid = mitigation_id
        want_inv = ga["expected_baseline_violation"]
        base = SEVERITY_LOOKUP.get(want_inv, 4)
        # Uniform criterion: a mitigation passes its run if it removes the violation
        # outright OR buys back at least one severity grade.
        if res.clean:
            ok, note = True, f"{fid} neutralizes"
        else:
            got = res.violations.get(want_inv, base)
            ok = got < base
            note = (f"{fid} mitigates: severity {base}->{got}" if ok
                    else f"{fid} ineffective: {list(res.violations)}")
    else:  # full-stack
        want_inv = ga["expected_baseline_violation"]
        base = SEVERITY_LOOKUP.get(want_inv, 4)
        if ga["mitigations_sufficient_alone"] == []:
            # Declared honest residual: no complete mitigation exists for this gray
            # area. Full stack must MITIGATE (severity drop), not eliminate.
            got = res.violations.get(want_inv, base)
            ok = res.clean or got < base
            note = ("full stack clean" if res.clean else
                    f"full stack mitigates ({base}->{got}) - no complete mitigation exists (declared)")
        else:
            ok = res.clean
            note = "full stack clean" if ok else f"FULL STACK LEAKED: {res.violations}"
    return {
        "kind": kind, "ga": ga["id"], "ga_title": ga["title"],
        "failure_class": ga["failure_class"], "variant": variant, "mitigation": mitigation_id,
        "seed": res.seed, "pass": ok, "note": note,
        "violations": res.violations, "outcome": res.outcome,
        "vacancy_steps": res.vacancy_steps, "real_case": res.real_case,
        "result": res,
    }


SEVERITY_LOOKUP = {
    "NoDualSovereignty": 4, "LegalityGate": 4, "SanctionsGate": 4,
    "FundConservation": 4, "DisputeRespect": 3, "BoundedVacancy": 3,
    "FundDestIntegrity": 3, "PrivacyPreservation": 2,
}


def run_replays() -> list[dict]:
    """Replay each real case: baseline model outcome must match the
    historically observed outcome class; full stack must be clean."""
    records = []
    cases = cases_by_id()
    by_class = {}
    for ga in gray_areas():
        by_class.setdefault(ga["failure_class"], []).append(ga)
    for cid, case in cases.items():
        for slot, seed in enumerate(SEEDS[:2]):
            classes = case["calibration"]["failure_classes"]
            # use the first failure class that has a registered pathogen
            fclass = next(c for c in classes if c in FAULTS)
            candidates = by_class[fclass]
            # prefer the gray area that actually cites this case
            ga = next((g for g in candidates if cid in g["real_cases"]),
                      candidates[0])
            params = {k: v for k, v in case["calibration"].items()
                      if k != "failure_classes" and v is not None}
            for variant, stack in (("baseline", MitigationStack()),
                                   ("full-stack", MitigationStack.full_stack())):
                res = _run_case(case, ga, params, stack, seed, slot, fclass)
                expected = case.get("model_replay_outcome", case["outcome_class"])
                if variant == "baseline":
                    ok = res.outcome == expected
                    note = ("model reproduces history" if ok else
                            f"model {res.outcome} != history {expected}")
                else:
                    ok = res.clean
                    note = ("protocol prevents/mitigates" if ok
                            else f"leaked: {res.violations}")
                records.append({
                    "kind": "replay", "ga": ga["id"], "case": cid,
                    "variant": variant, "seed": seed, "pass": ok, "note": note,
                    "violations": res.violations, "outcome": res.outcome,
                    "vacancy_steps": res.vacancy_steps, "result": res,
                })
    return records


def _run_case(case, ga, params, stack, seed, slot, fclass):
    from .model import Ctx
    import random as _random
    ctx_mitigation_levels = {} if stack.active_ids() == [] else _mitigation_levels(ga, stack)
    ctx = Ctx(rng=_random.Random(seed * 31 + slot), params=dict(params),
              mitigation_levels=ctx_mitigation_levels, mitigation_stack=stack)
    violations, outcome, vacancy, timeline = FAULTS[fclass](ctx)
    return SimResult(
        gray_area=ga["id"], failure_class=fclass, variant="replay",
        seed=seed, params=params, violations=violations, outcome=outcome,
        vacancy_steps=vacancy, timeline=timeline, real_calibration=True,
        real_case=case["id"],
    )
