"""Register integrity and the adversarial scorecard contract.

The test suite fails if any registered attack is EXPLOITED, if the register
is structurally broken, or if any entry claims a defense the code does not
have a test file for.
"""

import re
import unittest

from succession.attacks import run_all
from succession.registry import GrayAreaRegister

REGISTER = GrayAreaRegister.load()


class TestRegisterIntegrity(unittest.TestCase):
    def test_register_is_clean(self):
        self.assertEqual(REGISTER.integrity_report(), [])

    def test_exactly_22_entries(self):
        self.assertEqual(len(REGISTER.areas), 22)

    def test_ids_contiguous(self):
        self.assertEqual(
            REGISTER.ids(),
            [f"GA-{i:02d}" for i in range(1, 23)])

    def test_every_entry_has_module_and_test_reference(self):
        for area in REGISTER.areas:
            self.assertRegex(area.defense_module, r"^succession/.*\.py$")
            self.assertRegex(area.defense_test, r"^tests/.*")

    def test_referenced_defense_modules_exist(self):
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent
        for area in REGISTER.areas:
            self.assertTrue(
                (root / area.defense_module).exists(),
                f"{area.ga_id} references missing module {area.defense_module}")


class TestScorecard(unittest.TestCase):
    def test_no_exploits(self):
        outcomes = run_all()
        exploited = [o for o in outcomes if o.status == "EXPLOITED"]
        self.assertEqual(
            exploited, [],
            "guards failed for: "
            + ", ".join(f"{o.ga_id} ({o.note})" for o in exploited))

    def test_all_22_attacks_ran(self):
        outcomes = run_all()
        self.assertEqual([o.ga_id for o in outcomes], REGISTER.ids())

    def test_status_distribution_matches_register(self):
        outcomes = run_all()
        for o in outcomes:
            self.assertEqual(
                o.status, REGISTER.by_id(o.ga_id).defense_status,
                f"{o.ga_id}: attack outcome {o.status} != register claim "
                f"{REGISTER.by_id(o.ga_id).defense_status}")
        counts = REGISTER.counts()
        self.assertEqual(counts, {"BLOCKED": 18, "MITIGATED": 3, "OPEN": 1})


if __name__ == "__main__":
    unittest.main()
