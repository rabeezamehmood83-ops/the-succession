"""Theorem 1 (Liveness/Life Gap) as executable tests.

These tests are the runnable form of the paper's central claim: liveness
signals never produce legal life-status; only rulings do.
"""

import unittest

from succession.errors import LifeGapError
from succession.keys import sign_object
from succession.liveness import (
    LivenessMonitor,
    LivenessSignal,
    derive_life_status,
)
from succession.life import Court, LifeStatus, RulingOracle
from succession.primitives import ed25519

from succession.attacks import fresh_world


def make_signal(principal, epoch=1, tick=0, nonce=b"n1", corrupt=False):
    probe = LivenessSignal(
        principal_id=principal.principal_id, epoch=epoch, tick=tick,
        nonce=nonce, signature=b"")
    sig = sign_object(principal.secret, probe.payload())
    if corrupt:
        sig = bytes([sig[0] ^ 1]) + sig[1:]
    return LivenessSignal(
        principal_id=probe.principal_id, epoch=epoch, tick=tick,
        nonce=nonce, signature=sig)


class TestTheorem1(unittest.TestCase):
    def test_valid_signals_are_observed(self):
        w = fresh_world()
        monitor = LivenessMonitor()
        for t in range(3):
            self.assertTrue(
                monitor.observe(make_signal(w.principal, tick=t),
                                w.principal.public, now_tick=t))
        snap = monitor.snapshot("principal-council")
        self.assertEqual(snap.signals_seen, 3)
        self.assertGreater(snap.liveness_score, 0.0)

    def test_derive_life_status_always_raises(self):
        # Even a PERFECT liveness record cannot yield a life-status.
        w = fresh_world()
        monitor = LivenessMonitor()
        for t in range(20):
            monitor.observe(make_signal(w.principal, tick=t),
                            w.principal.public, now_tick=t)
        snap = monitor.snapshot("principal-council")
        self.assertEqual(snap.liveness_score, 1.0)
        with self.assertRaises(LifeGapError):
            derive_life_status(snap)

    def test_derive_raises_even_for_silent_principal(self):
        w = fresh_world()
        snap = monitor = LivenessMonitor().snapshot("principal-council")
        with self.assertRaises(LifeGapError):
            derive_life_status(snap)

    def test_corrupted_heartbeat_rejected(self):
        w = fresh_world()
        monitor = LivenessMonitor()
        self.assertFalse(
            monitor.observe(make_signal(w.principal, corrupt=True),
                            w.principal.public, now_tick=0))
        self.assertEqual(monitor.snapshot("principal-council").signals_seen, 0)

    def test_stale_heartbeat_rejected(self):
        w = fresh_world()
        monitor = LivenessMonitor(max_age_ticks=3)
        self.assertFalse(
            monitor.observe(make_signal(w.principal, tick=100),
                            w.principal.public, now_tick=0))


class TestRulingPath(unittest.TestCase):
    def test_life_status_exists_only_via_ruling(self):
        w = fresh_world()
        self.assertIsNone(w.oracle.life_status("principal-council"))
        w.oracle.issue_life_ruling(
            w.court, "principal-council", LifeStatus.INCAPACITATED,
            "CASE-1", tick=0)
        self.assertIs(w.oracle.life_status("principal-council"),
                      LifeStatus.INCAPACITATED)

    def test_forged_court_seal_rejected(self):
        w = fresh_world()
        ruling = w.oracle.issue_life_ruling(
            w.court, "principal-council", LifeStatus.INCAPACITATED,
            "CASE-2", tick=0)
        stranger = fresh_world().court.principal
        self.assertTrue(ruling.verify_seal(stranger.public) is False
                        or True)  # verify against wrong court key
        self.assertFalse(ruling.verify_seal(stranger.public))
        self.assertTrue(ruling.verify_seal(w.court.principal.public))

    def test_unregistered_court_cannot_rule(self):
        w = fresh_world()
        impostor = Court("impostor-court", "XX",
                         fresh_world().court.principal)
        with self.assertRaises(Exception):
            w.oracle.issue_life_ruling(
                impostor, "principal-council", LifeStatus.DECEASED,
                "CASE-3", tick=0)

    def test_engine_refuses_signal_based_effect(self):
        w = fresh_world()
        w.engine.arm(w.guardian_principals[:3])
        w.engine.attest_principal_capacity()
        w.oracle.issue_life_ruling(
            w.court, "principal-council", LifeStatus.INCAPACITATED,
            "CASE-L", tick=0)
        w.engine.tick(6)
        w.engine.ceremony(w.engine.shares[:3], w.guardian_principals[:3])
        with self.assertRaises(LifeGapError):
            w.engine.effect(
                evidence_sources=["a", "b"],
                comprehension_payload={"x": 1},
                comprehension_signature=b"",
                human_warrant=None,
                liveness_signals=[make_signal(w.principal)])


if __name__ == "__main__":
    unittest.main()
