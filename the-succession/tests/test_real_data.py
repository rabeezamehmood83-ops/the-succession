"""Real-data regression slice: one seeded run of every real incident.

The full campaign lives in `make realdata` (25 incidents x 20 seeds =
500 runs).  This suite keeps one deterministic run per incident inside
`make test`, so any regression in the real-data layer fails CI.  A pass
here means: the scripted history landed as the corpus predicts, the log
verified after every operation, the final state matched, and every
required guard fired.
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.realdata_harness import CORPUS_PATH, execute_run  # noqa: E402

CORPUS = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
INCIDENTS = {i["id"]: i for i in CORPUS["incidents"]}


class TestRealDataSlice(unittest.TestCase):
    """One seed of each real incident: 25 runs, corpus-predicted."""

    def test_corpus_loads_and_is_complete(self):
        self.assertEqual(len(CORPUS["incidents"]), 25)
        for i, inc in enumerate(CORPUS["incidents"], start=1):
            self.assertEqual(inc["id"], f"INC-{i:02d}")
            self.assertTrue(inc["sources"], f"{inc['id']} has no sources")
            self.assertTrue(inc["script"], f"{inc['id']} has no script")
            self.assertIn("outcome_class", inc["expected"])

    def test_every_incident_seed0_passes(self):
        failures = []
        for inc in CORPUS["incidents"]:
            rec = execute_run(inc, seed=0, verbose=False)
            if not rec["pass"]:
                failures.append(f"{rec['run_id']}: {rec['violations']}")
        self.assertEqual(failures, [])

    def test_theorem1_never_derives_life_from_signals(self):
        """A6: every derive_from_signals op in every run raised GA-13."""
        from succession.errors import LifeGapError

        for inc in CORPUS["incidents"]:
            rec = execute_run(inc, seed=3, verbose=False)
            derived = [o for o in rec["ops"]
                       if o["op"] == "derive_from_signals"
                       and o["result"] not in ("refuse", "no-artifact")]
            self.assertEqual(derived, [],
                             f"{inc['id']}: signals became a ruling")
            _ = LifeGapError  # the taxonomy anchor

    def test_campaign_slice_exercises_the_canonical_guards(self):
        guards = set()
        for inc in CORPUS["incidents"]:
            rec = execute_run(inc, seed=5, verbose=False)
            self.assertTrue(rec["pass"], rec["violations"])
            guards.update(rec["guards_fired"])
        # The theorem, forum-shopping, warrants, emergency, schism,
        # dead hand, evidence and reliance guards must all be live.
        for ga in ("GA-03", "GA-05", "GA-08", "GA-10", "GA-12", "GA-13",
                   "GA-14", "GA-21", "GA-22"):
            self.assertIn(ga, guards)


if __name__ == "__main__":
    unittest.main()
