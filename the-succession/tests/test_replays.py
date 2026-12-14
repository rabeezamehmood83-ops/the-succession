"""Real-case replays: does the model reproduce history, and would the full
mitigation stack have prevented it?"""

import unittest

from tests.test_matrix import get_records


class TestReplays(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, cls.replays = get_records()

    def test_8_cases_replayed(self):
        cases = {r["case"] for r in self.replays}
        self.assertEqual(cases, {"the-dao-2016", "parity-multisig-2017",
                                 "quadrigacx-2018-2019", "mtgox-2014",
                                 "kleiman-wright-2018-2024",
                                 "tornado-cash-2022-2025", "satoshi-dormancy",
                                 "howells-2025"})

    def test_each_case_baseline_matches_history(self):
        for case in ("the-dao-2016", "parity-multisig-2017", "quadrigacx-2018-2019",
                     "mtgox-2014", "kleiman-wright-2018-2024",
                     "tornado-cash-2022-2025", "satoshi-dormancy", "howells-2025"):
            with self.subTest(case=case):
                runs = [r for r in self.replays
                        if r["case"] == case and r["variant"] == "baseline"]
                self.assertEqual(len(runs), 2)
                self.assertTrue(all(r["pass"] for r in runs),
                                f"{case}: {runs[0]['note']}")

    def test_each_case_full_stack_clean(self):
        for case in ("the-dao-2016", "parity-multisig-2017", "quadrigacx-2018-2019",
                     "mtgox-2014", "kleiman-wright-2018-2024",
                     "tornado-cash-2022-2025", "satoshi-dormancy", "howells-2025"):
            with self.subTest(case=case):
                runs = [r for r in self.replays
                        if r["case"] == case and r["variant"] == "full-stack"]
                self.assertEqual(len(runs), 2)
                self.assertTrue(all(r["pass"] for r in runs),
                                f"{case}: {runs[0]['note']}")


if __name__ == "__main__":
    unittest.main()
