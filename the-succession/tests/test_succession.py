"""End-to-end engine behavior: lawful path, plus one negative test per guard."""

import unittest

from succession.attacks import (
    drive_to_ceremony,
    fresh_world,
    make_warrant,
    comprehension,
)
from succession.errors import GrayAreaViolation, LifeGapError, SchismError
from succession.life import LifeStatus, SuccessionOutcome
from succession.succession import State


class TestLawfulPath(unittest.TestCase):
    def test_full_handover(self):
        w = fresh_world()
        drive_to_ceremony(w)
        cp, cs = comprehension(w)
        w.engine.effect(
            evidence_sources=["court-filing", "notarized-record"],
            comprehension_payload=cp, comprehension_signature=cs,
            human_warrant=make_warrant(w))
        self.assertIs(w.engine.state, State.EFFECTED)
        self.assertTrue(w.engine.log.verify())

    def test_challenge_then_upheld_ruling_returns_to_armed(self):
        w = fresh_world()
        w.engine.arm(w.guardian_principals[:3])
        case = w.engine.challenge(
            "public-advocate", "successor unfit", bond=10,
            evidence_sources=["s1", "s2"])
        self.assertIs(w.engine.state, State.DISPUTED)
        w.engine.resolve_challenge(
            w.court, case, SuccessionOutcome.PROCEED,
            reasoning_digest="challenge dismissed", judges=["j1", "j2", "j3"])
        self.assertIs(w.engine.state, State.ARMED)


class TestGuards(unittest.TestCase):
    def test_challenge_without_standing(self):
        w = fresh_world()
        w.engine.arm(w.guardian_principals[:3])
        with self.assertRaises(GrayAreaViolation) as cm:
            w.engine.challenge("stranger", "x", bond=1, evidence_sources=["a", "b"])
        self.assertEqual(cm.exception.ga_id, "GA-01")

    def test_ceremony_blocked_during_window(self):
        w = fresh_world()
        w.engine.arm(w.guardian_principals[:3])
        w.engine.attest_principal_capacity()
        with self.assertRaises(Exception):
            w.engine.ceremony(w.engine.shares[:3], w.guardian_principals[:3])

    def test_double_effect_is_schism(self):
        w = fresh_world()
        drive_to_ceremony(w)
        cp, cs = comprehension(w)
        w.engine.effect(
            evidence_sources=["a", "b"], comprehension_payload=cp,
            comprehension_signature=cs, human_warrant=make_warrant(w))
        self.assertIs(w.engine.state, State.EFFECTED)
        with self.assertRaises(SchismError):
            w.engine.effect(
                evidence_sources=["a", "b"], comprehension_payload=cp,
                comprehension_signature=cs, human_warrant=make_warrant(w))

    def test_emergency_veto_suspends_effect(self):
        w = fresh_world()
        drive_to_ceremony(w)
        cp, cs = comprehension(w)
        w.engine.emergency_seize("someone", "crisis",
                                 expires_at=w.engine.now + 3)
        with self.assertRaises(GrayAreaViolation) as cm:
            w.engine.effect(
                evidence_sources=["a", "b"], comprehension_payload=cp,
                comprehension_signature=cs, human_warrant=make_warrant(w))
        self.assertEqual(cm.exception.ga_id, "GA-10")

    def test_expired_warrant_rejected(self):
        w = fresh_world()
        drive_to_ceremony(w)
        cp, cs = comprehension(w)
        with self.assertRaises(GrayAreaViolation) as cm:
            w.engine.effect(
                evidence_sources=["a", "b"], comprehension_payload=cp,
                comprehension_signature=cs,
                human_warrant=make_warrant(w, valid_until=0))
        self.assertEqual(cm.exception.ga_id, "GA-12")

    def test_nonhuman_officer_rejected(self):
        w = fresh_world()
        drive_to_ceremony(w)
        cp, cs = comprehension(w)
        ai_officer = fresh_world().successor
        with self.assertRaises(GrayAreaViolation) as cm:
            w.engine.effect(
                evidence_sources=["a", "b"], comprehension_payload=cp,
                comprehension_signature=cs,
                human_warrant=make_warrant(w, officer=ai_officer))
        self.assertEqual(cm.exception.ga_id, "GA-03")

    def test_wrong_epoch_warrant_rejected(self):
        w = fresh_world()
        drive_to_ceremony(w)
        cp, cs = comprehension(w)
        with self.assertRaises(GrayAreaViolation) as cm:
            w.engine.effect(
                evidence_sources=["a", "b"], comprehension_payload=cp,
                comprehension_signature=cs,
                human_warrant=make_warrant(w, epoch=2))
        self.assertEqual(cm.exception.ga_id, "GA-12")

    def test_register_mutation_after_arm(self):
        w = fresh_world()
        drive_to_ceremony(w)
        cp, cs = comprehension(w)
        w.register._source_bytes = b"tampered"
        with self.assertRaises(GrayAreaViolation) as cm:
            w.engine.effect(
                evidence_sources=["a", "b"], comprehension_payload=cp,
                comprehension_signature=cs, human_warrant=make_warrant(w))
        self.assertEqual(cm.exception.ga_id, "GA-20")


if __name__ == "__main__":
    unittest.main()
