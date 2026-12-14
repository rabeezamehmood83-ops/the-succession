"""The >=500-run scenario matrix and real-case replays (shared cache)."""

import unittest

from engine.matrix import run_matrix, run_replays

_CACHE = {}


def get_records():
    if "m" not in _CACHE:
        _CACHE["m"] = run_matrix()
        _CACHE["r"] = run_replays()
    return _CACHE["m"], _CACHE["r"]


class TestMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, cls.replays = get_records()

    def test_total_runs_at_least_500(self):
        total = len(self.records) + len(self.replays)
        self.assertGreaterEqual(total, 500, f"only {total} scenario runs")

    def test_all_matrix_runs_pass(self):
        failed = [r for r in self.records if not r["pass"]]
        self.assertEqual(failed, [],
                         f"{len(failed)} failed: " +
                         "; ".join(f"{r['ga']}/{r['variant']}/s{r['seed']}: {r['note']}"
                                   for r in failed[:10]))

    def test_all_replays_pass(self):
        failed = [r for r in self.replays if not r["pass"]]
        self.assertEqual(failed, [],
                         "; ".join(f"{r['case']}/{r['variant']}: {r['note']}"
                                   for r in failed))

    def test_every_baseline_confirms_its_gray_area(self):
        bases = [r for r in self.records if r["kind"] == "baseline"]
        self.assertEqual(len(bases), 22 * 6)
        self.assertTrue(all(r["pass"] for r in bases))

    def test_every_full_stack_run_clean(self):
        full = [r for r in self.records if r["kind"] == "full-stack"]
        self.assertEqual(len(full), 22 * 6)
        self.assertTrue(all(r["pass"] for r in full))

    def test_real_data_slots_present(self):
        # first 3 of 6 seed slots per variant use exact real-case calibration
        # (15 of 22 gray areas have a linked case covering their failure
        # class); plus 32 direct replay runs
        real = [r for r in self.records if r["real_case"]]
        self.assertGreater(len(real), 150)
        self.assertGreater(len(self.replays), 30)


if __name__ == "__main__":
    unittest.main()
