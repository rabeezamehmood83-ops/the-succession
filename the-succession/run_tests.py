#!/usr/bin/env python3
"""The Succession -- full verification run (stdlib only, zero cost).

Runs: unit/integrity tests, exhaustive finite model check, the >=500-run
gray-area matrix (real-case-calibrated + axis-sampled), and real-case
replays. Writes report/test-report.json and report/test-report.md.
"""

import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

BANNER = r"""
=====================================================================
   _____ _____ ____  _____ _____ ____  _   _ _____  _____ _____
  |_   _| ____/ __ \|  ___| ____/ ___|| | | |/ _ \ \/ / __|_   _|
    | | |  _|| |  | | |_  |  _|\___ \| | | | | | \  /\__ \ | |
    | | | |__| |__| |  _| | |___ ___) | |_| | |_| /  / ___/| |
    |_| |_____\____/|_|   |_____|____/ \___/ \___/_/\_\___||_|
   Trust-root succession protocol -- verification run
=====================================================================
"""


def main() -> int:
    print(BANNER)
    t0 = time.time()

    print("[1/4] Unit + integrity + model-check tests ...")
    loader = unittest.TestLoader()
    suite = loader.discover(str(ROOT / "tests"),
                            top_level_dir=str(ROOT))
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    unit_ok = result.wasSuccessful()

    print("\n[2/4] Building the gray-area matrix (22 areas x variants x 6 seeds) ...")
    from tests.test_matrix import get_records
    m, r = get_records()
    matrix_ok = all(x["pass"] for x in m)
    replays_ok = all(x["pass"] for x in r)

    print("[3/4] Exhaustive finite model check ...")
    from engine import modelcheck
    mc = modelcheck.run()
    a, b = mc["config_A_protocol"], mc["config_B_theorem_demo"]
    print(f"      Config A (protocol) : {a['states']} states, "
          f"dual={a['NoDualSovereignty']}, gate={a['LegalityGate']}, "
          f"dispute={a['DisputeRespect']}, liveness={a['liveness']}")
    print(f"      Config B (theorem)  : {b['states']} states, "
          f"dual={b['NoDualSovereignty']}"
          + (f" (witness {b['witness_path_steps']} steps)" if b["witness_path_steps"] else ""))

    print("[4/4] Writing reports ...")
    from engine.report import build, write
    rep = build(m, r)
    path = write(rep)

    total_tests = rep["totals"]["tests"] + result.testsRun + 2
    print("\n" + "=" * 69)
    print(f"  scenario runs (matrix+replays+2 modelcheck): {rep['totals']['tests']}")
    print(f"  unittest cases                            : {result.testsRun}")
    print(f"  TOTAL verification tests                  : {total_tests}")
    print(f"  passed {rep['totals']['passed']}/{rep['totals']['tests']} scenario runs; "
          f"failures={rep['totals']['failed']}")
    print(f"  report: {path.parent.name}/test-report.md + .json")
    print(f"  elapsed: {time.time() - t0:.1f}s")
    print("=" * 69)

    ok = unit_ok and matrix_ok and replays_ok and rep["totals"]["failed"] == 0
    print("  RESULT: ALL GREEN" if ok else "  RESULT: FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
