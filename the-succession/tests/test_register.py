"""Register integrity: the data IS the protocol's source of truth."""

import unittest

from engine.data import load_register, mitigations_by_id, cases_by_id, gray_areas
from engine.pathogens import FAULTS


class TestRegister(unittest.TestCase):
    def setUp(self):
        self.reg = load_register()
        self.mitigations = mitigations_by_id()
        self.cases = cases_by_id()
        self.gas = self.reg["gray_areas"]

    def test_22_gray_areas_sequential(self):
        self.assertEqual(len(self.gas), 22)
        for i, ga in enumerate(self.gas, start=1):
            self.assertEqual(ga["id"], f"GA-{i:02d}")

    def test_15_mitigations(self):
        self.assertEqual(len(self.mitigations), 15)
        for i in range(1, 16):
            self.assertIn(f"M-{i:02d}", self.mitigations)

    def test_gray_area_schema(self):
        for ga in self.gas:
            for key in ("id", "title", "failure_class", "description", "severity",
                        "gap_ref", "parameters", "adversary",
                        "expected_baseline_violation", "expected_baseline_outcome",
                        "mitigations_applicable", "mitigations_sufficient_alone", "real_cases"):
                self.assertIn(key, ga, f"{ga['id']} missing {key}")
            self.assertIn(ga["failure_class"], FAULTS)
            self.assertIn(ga["expected_baseline_violation"],
                          self.reg["invariants"])
            self.assertIn(ga["expected_baseline_outcome"],
                          self.reg["outcome_classes"])
            self.assertIn(ga["severity"], ("critical", "high", "medium"))
            self.assertIn(ga["gap_ref"],
                          {"verification-asymmetry", "rollback-semantics-of-sovereignty",
                           "legitimacy-under-asymmetry"})

    def test_cross_references(self):
        for ga in self.gas:
            for fid in ga["mitigations_applicable"]:
                self.assertIn(fid, self.mitigations, f"{ga['id']} -> unknown {fid}")
                self.assertIn(ga["failure_class"],
                              self.mitigations[fid]["neutralizes"],
                              f"{fid} does not target {ga['failure_class']}")
            for fid in ga["mitigations_sufficient_alone"]:
                self.assertIn(fid, ga["mitigations_applicable"])
            for cid in ga["real_cases"]:
                self.assertIn(cid, self.cases, f"{ga['id']} -> unknown case {cid}")

    def test_ga10_honest_no_single_mitigation(self):
        ga10 = next(g for g in self.gas if g["id"] == "GA-10")
        self.assertEqual(ga10["mitigations_sufficient_alone"], [])

    def test_mitigation_schema(self):
        for fid, f in self.mitigations.items():
            for key in ("id", "name", "pillar", "mechanism", "neutralizes",
                        "threats", "parameters", "cost_units", "residual_risk"):
                self.assertIn(key, f, f"{fid} missing {key}")
            for cls in f["neutralizes"]:
                self.assertIn(cls, FAULTS, f"{fid} neutralizes unknown class {cls}")
            for gid in f["threats"]:
                self.assertTrue(gid.startswith("GA-"))

    def test_cases_schema(self):
        self.assertEqual(len(self.cases), 8)
        for cid, c in self.cases.items():
            for key in ("id", "name", "year", "summary", "timeline",
                        "outcome_class", "gray_areas", "calibration", "sources"):
                self.assertIn(key, c, f"{cid} missing {key}")
            self.assertIn(c["outcome_class"], self.reg["outcome_classes"])
            self.assertTrue(c["sources"], f"{cid} has no sources")
            if "model_replay_outcome" in c:
                self.assertIn(c["model_replay_outcome"], self.reg["outcome_classes"])
            for fcls in c["calibration"]["failure_classes"]:
                self.assertIn(fcls, FAULTS)
            for gid in c["gray_areas"]:
                self.assertTrue(gid.startswith("GA-"))

    def test_real_calibration_matches_register_axes(self):
        """Calibration values fed into the grid must be drawn from the same
        ranges the register declares (real data drives the grid honestly)."""
        ga05 = next(g for g in self.gas if g["id"] == "GA-05")
        qcal = self.cases["quadrigacx-2018-2019"]["calibration"]
        self.assertIn(qcal["determination_delay_steps"],
                      ga05["parameters"]["determination_delay_steps"])
        self.assertIn(qcal["custody_search_steps"],
                      ga05["parameters"]["custody_search_steps"])

    def test_every_failure_class_covered_by_register(self):
        used = {g["failure_class"] for g in self.gas}
        self.assertEqual(used, set(FAULTS.keys()))

    def test_every_mitigation_targeted_by_some_ga(self):
        targeted = set()
        for ga in self.gas:
            targeted.update(ga["mitigations_applicable"])
        self.assertEqual(targeted, set(self.mitigations.keys()))

    def test_every_real_case_mapped_to_some_ga(self):
        mapped = set()
        for ga in self.gas:
            mapped.update(ga["real_cases"])
        self.assertEqual(mapped, set(self.cases.keys()))


if __name__ == "__main__":
    unittest.main()
