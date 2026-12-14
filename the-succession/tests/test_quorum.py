"""Quorum mechanics: threshold, rotation bounds, schism, log integrity."""

import unittest

from succession.attacks import fresh_world
from succession.errors import GrayAreaViolation, SchismError
from succession.keys import Principal, sign_object
from succession.quorum import Guardian, Quorum, QuorumPolicy, SuccessionLog


class TestQuorum(unittest.TestCase):
    def test_threshold_enforced(self):
        w = fresh_world()
        payload = {"act": "ARM", "epoch": 1}
        two = {g.principal.principal_id: sign_object(
                   g.principal.secret, payload)
               for g in w.engine.quorum.members[:2]}
        with self.assertRaises(GrayAreaViolation):
            w.engine.quorum.require_threshold(payload, two)
        three = {g.principal.principal_id: sign_object(
                     g.principal.secret, payload)
                 for g in w.engine.quorum.members[:3]}
        result = w.engine.quorum.require_threshold(payload, three)
        self.assertEqual(result, {"weight": 3, "threshold": 3})

    def test_nonmember_signatures_never_count(self):
        w = fresh_world()
        payload = {"act": "ARM"}
        outsiders = [Principal.generate(f"o{i}", "HUMAN", "ZZ")
                     for i in range(4)]
        sigs = {p.principal_id: sign_object(p.secret, payload)
                for p in outsiders}
        with self.assertRaises(GrayAreaViolation):
            w.engine.quorum.require_threshold(payload, sigs)

    def test_theseus_bound(self):
        w = fresh_world()
        old = w.engine.quorum.members
        # Replace one guardian: allowed.
        one_new = [Guardian(Principal.generate("new-1", "HUMAN", "ZZ"))] + old[1:]
        w.engine.quorum.validate_rotation(old, one_new)
        # Replace two: blocked.
        two_new = [Guardian(Principal.generate(f"new-{i}", "HUMAN", "ZZ"))
                   for i in range(2)] + old[2:]
        with self.assertRaises(GrayAreaViolation):
            w.engine.quorum.validate_rotation(old, two_new)

    def test_schism_duplicate_seats(self):
        w = fresh_world()
        doubled = w.engine.quorum.members + [w.engine.quorum.members[0]]
        with self.assertRaises(SchismError):
            Quorum(doubled, w.policy, "selector")

    def test_diversity_floor(self):
        principals = [Principal.generate(f"g{i}", "HUMAN", "XX")
                      for i in range(5)]
        with self.assertRaises(GrayAreaViolation):
            Quorum([Guardian(p) for p in principals],
                   QuorumPolicy(min_jurisdictions=2), "selector")


class TestSuccessionLog(unittest.TestCase):
    def test_chain_verifies(self):
        log = SuccessionLog()
        for i in range(5):
            log.append("EVENT", {"i": i}, i)
        self.assertTrue(log.verify())

    def test_tampering_detected(self):
        log = SuccessionLog()
        for i in range(5):
            log.append("EVENT", {"i": i}, i)
        log._payloads[2] = {"i": 999}  # rewrite history
        self.assertFalse(log.verify())


if __name__ == "__main__":
    unittest.main()
