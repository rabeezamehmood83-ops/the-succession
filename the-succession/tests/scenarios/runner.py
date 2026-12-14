"""The Succession — scenario runner: the 500+-execution engine.

Runs every gray-area register entry over its parameter grid:
    k in {3,4,5} x adversary {none,active} x destroy {T,F} x escrow {F,T}
    = 24 executions/entry x 22 entries = 528 executions
Parameters are anchored in documented real cases (register/real_cases.json).
Writes tests/results/scenario_results.json.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tests.scenarios.simulation import SCENARIOS, World  # noqa: E402


def build_grid():
    grid = []
    for k in (3, 4, 5):
        for adv in ("none", "active"):
            for destroy in (True, False):
                for escrow in (False, True):
                    grid.append({"k": k, "n": k + 2, "adversary": adv,
                                 "destroy": destroy, "escrow": escrow})
    return grid


def run() -> dict:
    register = json.loads((ROOT / "register" / "gray-area-register.json").read_text())
    entries = register["entries"]
    grid = build_grid()
    results = {"grid_size": len(grid), "entries": len(entries),
               "executions": 0, "checks": 0, "failed_checks": 0,
               "failures": [], "per_entry": {}}
    for entry in entries:
        fn = SCENARIOS[entry["scenario"]]
        per = {"executions": 0, "checks": 0, "failed": 0}
        for i, params in enumerate(grid):
            seed = int(hashlib.sha256(f"{entry['id']}|{i}".encode()).hexdigest()[:12], 16)
            w = World(seed, params, entry)
            try:
                note = fn(w, params)
            except Exception as e:  # noqa: BLE001 — record anything unexpected
                note = f"UNEXPECTED {type(e).__name__}: {e}"
                w.checks.append(("no_unexpected_error", False, repr(e)))
            w.check_invariants()
            results["executions"] += 1
            per["executions"] += 1
            for name, ok, note2 in w.checks:
                results["checks"] += 1
                per["checks"] += 1
                if not ok:
                    results["failed_checks"] += 1
                    per["failed"] += 1
                    if len(results["failures"]) < 200:
                        results["failures"].append({
                            "entry": entry["id"], "combo": params,
                            "check": name, "note": note2})
        results["per_entry"][entry["id"]] = per
    outdir = ROOT / "tests" / "results"
    outdir.mkdir(exist_ok=True)
    (outdir / "scenario_results.json").write_text(json.dumps(results, indent=1))
    return results


if __name__ == "__main__":
    r = run()
    print(f"executions={r['executions']} checks={r['checks']} "
          f"failed={r['failed_checks']}")
    for eid, per in r["per_entry"].items():
        flag = "OK " if per["failed"] == 0 else "FAIL"
        print(f"  [{flag}] {eid}: {per['executions']} exec, "
              f"{per['checks']} checks, {per['failed']} failed")
    sys.exit(1 if r["failed_checks"] else 0)
