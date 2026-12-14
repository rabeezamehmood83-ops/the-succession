"""Scenario construction: real-case calibration + register axis sampling."""

from __future__ import annotations

import random

from .data import cases_by_id

SEEDS = [7, 13, 29, 47, 83, 101]
REAL_SEED_SLOTS = 3  # first 3 seed slots use exact real-case calibration


def _sample_axes(rng: random.Random, params_spec: dict) -> dict:
    out = {}
    for key, values in params_spec.items():
        if isinstance(values, list) and values:
            out[key] = rng.choice(values)
        else:
            out[key] = values
    return out


def _calibration_for(ga: dict, cases: dict) -> tuple[dict, str] | None:
    """Find the first real case whose calibration covers this gray area's
    failure class."""
    for cid in ga.get("real_cases", []):
        case = cases.get(cid)
        if not case:
            continue
        cal = case.get("calibration", {})
        if ga["failure_class"] in cal.get("failure_classes", []):
            return cal, cid
    return None


def build_params(ga: dict, seed: int, slot: int, use_real: bool) -> tuple[dict, bool, str | None]:
    """Build scenario parameters.

    use_real=True  -> parameters are taken verbatim from the linked real case's
                      calibration block (public, documented facts/values).
    use_real=False -> parameters are sampled from the register's axis grid.
    """
    rng = random.Random(seed * 1009 + slot)
    params = _sample_axes(rng, ga.get("parameters", {}))
    params["seed"] = seed
    params["slot"] = slot

    cases = cases_by_id()
    if ga["id"] == "GA-04":
        params["emergency"] = True

    if use_real:
        cal = _calibration_for(ga, cases)
        if cal:
            caldata, cid = cal
            for k, v in caldata.items():
                if k == "failure_classes" or v is None:
                    continue
                params[k] = v
            return params, True, cid
    return params, False, None


def variants_for(ga: dict) -> list[tuple[str, str | None]]:
    """(variant name, mitigation id or None). Baseline first, then each single mitigation,
    then the full stack."""
    out = [("baseline", None)]
    for fid in ga["mitigations_applicable"]:
        out.append((f"mitigation:{fid}", fid))
    out.append(("full-stack", "ALL"))
    return out
