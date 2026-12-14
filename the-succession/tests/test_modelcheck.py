"""Exhaustive finite model check: the Python mirror of succession.tla."""

import unittest

from engine import modelcheck


class TestModelCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.good = modelcheck.explore(guarded=True)
        cls.bad = modelcheck.explore(guarded=False)

    def test_configA_state_space_exhausted(self):
        # guards PRUNE the reachable space (fewer states than the unguarded
        # config); both spaces are explored exhaustively regardless of size
        self.assertGreater(self.good["states"], 150)
        self.assertLess(self.good["states"], 200000)
        self.assertLess(self.good["states"], self.bad["states"])

    def test_configA_no_dual_sovereignty(self):
        self.assertIsNone(self.good["dual_witness"])

    def test_configA_legality_gate(self):
        self.assertIsNone(self.good["gate_witness"])

    def test_configA_dispute_respect(self):
        # action-level check: no activation transition ever starts from an
        # open/upheld dispute (a dismissed dispute does not block)
        self.assertTrue(modelcheck.activation_edges_ok(self.good["states_set"], True))

    def test_configB_ignores_disputes(self):
        # in the unguarded (crypto-only) config, the same check FAILS:
        # activations fire while disputes are open/upheld
        self.assertFalse(modelcheck.activation_edges_ok(self.bad["states_set"], False))

    def test_configA_liveness(self):
        self.assertTrue(modelcheck.liveness_holds(self.good))

    def test_configB_theorem_dual_sovereignty_reachable(self):
        """Without the legality gate (crypto-only succession), two live roots
        ARE reachable. The Liveness/Life Gap theorem, made mechanical."""
        self.assertIsNotNone(self.bad["dual_witness"])
        path = modelcheck.witness_path(self.bad, self.bad["dual_witness"])
        self.assertGreater(len(path), 2)


if __name__ == "__main__":
    unittest.main()
