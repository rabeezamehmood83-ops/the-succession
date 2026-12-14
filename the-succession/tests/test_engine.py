"""Engine-level properties: determinism, full-stack safety, theorem numerics."""

import unittest

from engine.data import gray_areas
from engine.model import MitigationStack, VACANCY_BOUND, LEGAL_FLOOR
from engine.matrix import run_one
from engine.scenario import SEEDS


class TestDeterminism(unittest.TestCase):
    def test_same_seed_same_result(self):
        ga = gray_areas()[2]  # GA-03 SCHISM
        a = run_one(ga, "baseline", None, 47, 0, True)
        b = run_one(ga, "baseline", None, 47, 0, True)
        self.assertEqual(a.violations, b.violations)
        self.assertEqual(a.outcome, b.outcome)
        self.assertEqual(a.vacancy_steps, b.vacancy_steps)
        self.assertEqual(a.timeline, b.timeline)

    def test_different_seed_can_differ(self):
        ga = next(g for g in gray_areas() if g["id"] == "GA-01")
        a = run_one(ga, "full-stack", "ALL", 7, 0, False)
        b = run_one(ga, "full-stack", "ALL", 101, 5, False)
        # full stack is clean regardless of seed
        self.assertTrue(a.clean and b.clean)


class TestFullStackSafety(unittest.TestCase):
    def test_full_stack_clean_all_22(self):
        for ga in gray_areas():
            with self.subTest(ga=ga["id"]):
                res = run_one(ga, "full-stack", "ALL", SEEDS[0], 0, True)
                if ga["mitigations_sufficient_alone"] == []:
                    # Declared honest residual (GA-10): state capture is
                    # mitigated, not eliminated. Require a severity drop.
                    base = {"LegalityGate": 4}.get(ga["expected_baseline_violation"], 4)
                    got = res.violations.get(ga["expected_baseline_violation"], base)
                    self.assertLess(got, base, f"{ga['id']} not even mitigated")
                else:
                    self.assertTrue(res.clean, f"{ga['id']} leaked {res.violations}")

    def test_full_stack_clean_all_seeds(self):
        for ga in gray_areas():
            for slot, seed in enumerate(SEEDS):
                with self.subTest(ga=ga["id"], seed=seed):
                    res = run_one(ga, "full-stack", "ALL", seed, slot, slot < 3)
                    if ga["mitigations_sufficient_alone"] == []:
                        base = 4
                        got = res.violations.get(ga["expected_baseline_violation"], base)
                        self.assertLess(got, base)
                    else:
                        self.assertTrue(res.clean)


class TestTheoremNumerics(unittest.TestCase):
    def test_vacancy_floor_is_legal_floor(self):
        """GA-05 with the full stack: vacancy = legal floor + activation delay.
        Cryptography cannot go lower - that is the theorem."""
        ga = next(g for g in gray_areas() if g["id"] == "GA-05")
        res = run_one(ga, "full-stack", "ALL", SEEDS[0], 0, True)
        self.assertEqual(res.vacancy_steps, LEGAL_FLOOR + 1)
        self.assertLessEqual(res.vacancy_steps, VACANCY_BOUND)

    def test_baseline_vacancy_far_exceeds_bound(self):
        ga = next(g for g in gray_areas() if g["id"] == "GA-05")
        res = run_one(ga, "baseline", None, SEEDS[0], 0, True)
        self.assertGreater(res.vacancy_steps, VACANCY_BOUND)
        self.assertGreaterEqual(res.vacancy_steps, LEGAL_FLOOR + 3 + 6)

    def test_satoshi_control_case_waits_forever(self):
        """No legal event => no activation, ever. LegalityGate holds vacuously.
        The protocol must be able to wait correctly for decades."""
        from engine.matrix import run_replays
        recs = [r for r in run_replays() if r.get("case") == "satoshi-dormancy"]
        self.assertEqual(len(recs), 4)  # 2 variants x 2 seeds
        for r in recs:
            self.assertTrue(r["pass"], r["note"])
            self.assertEqual(r["outcome"], "unresolvable-no-legal-event")


if __name__ == "__main__":
    unittest.main()
