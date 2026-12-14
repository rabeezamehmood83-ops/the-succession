"""The Succession — master test runner.

Usage:  python3 tests/run_all.py
Runs unit tests + the 528-execution scenario engine; writes
tests/results/all_results.json; exits non-zero on any failure.
"""
import importlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.scenarios.runner import run as run_scenarios  # noqa: E402

UNIT_MODULES = ["tests.test_crypto", "tests.test_protocol"]


def run_unit() -> dict:
    out = {"tests": 0, "failed": 0, "failures": []}
    for mod_name in UNIT_MODULES:
        mod = importlib.import_module(mod_name)
        for name in sorted(dir(mod)):
            if not name.startswith("test_"):
                continue
            fn = getattr(mod, name)
            out["tests"] += 1
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                out["failed"] += 1
                out["failures"].append({"test": f"{mod_name}.{name}",
                                        "error": repr(e)})
    return out


def main() -> int:
    t0 = time.time()
    unit = run_unit()
    scen = run_scenarios()
    total = {
        "unit": unit,
        "scenarios": {k: v for k, v in scen.items() if k != "failures"},
        "runtime_seconds": round(time.time() - t0, 2),
    }
    outdir = ROOT / "tests" / "results"
    outdir.mkdir(exist_ok=True)
    (outdir / "all_results.json").write_text(json.dumps(total, indent=1))

    print("=" * 64)
    print("The Succession — test results")
    print("=" * 64)
    print(f"unit tests          : {unit['tests']} "
          f"({unit['failed']} failed)")
    print(f"scenario executions : {scen['executions']} "
          f"(grid {scen['grid_size']} x {scen['entries']} entries)")
    print(f"invariant checks    : {scen['checks']} "
          f"({scen['failed_checks']} failed)")
    print(f"runtime             : {total['runtime_seconds']}s")
    for f in unit["failures"][:10]:
        print(f"  [UNIT FAIL] {f['test']}: {f['error']}")
    for f in scen["failures"][:10]:
        print(f"  [SCEN FAIL] {f['entry']} {f['combo']}: {f['check']} — {f['note']}")
    ok = unit["failed"] == 0 and scen["failed_checks"] == 0
    print("RESULT:", "ALL GREEN" if ok else "FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
