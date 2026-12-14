"""Unit tests — protocol semantics and the Life-Gap state machine."""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from succession import (  # noqa: E402
    Channel,
    Event,
    KeyRing,
    ProtocolViolation,
    RulingLevel,
    RulingOutcome,
    SuccessionProtocol,
    VaultState,
)
from tests.scenarios.simulation import World  # noqa: E402

ENTRY = {"id": "UNIT", "title": "unit", "summary": "", "gray": "",
         "real_case": None, "mitigations": [], "invariants": [], "scenario": "g01"}


def _world(params=None, entry=None):
    p = {"k": 3, "n": 5, "adversary": "none", "destroy": False, "escrow": False}
    p.update(params or {})
    return World(1234567, p, entry or ENTRY)


def _happy_path(w, cid=None):
    w.advance(3)
    cid = cid or w.file(w.guardians[0])
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    return cid


def test_happy_path_reaches_succeeded():
    w = _world()
    _happy_path(w)
    assert w.proto.state == VaultState.SUCCEEDED
    assert w.proto.all_invariants_hold()


def test_liveness_tiers_escalate_to_suspect():
    w = _world()
    w.advance(3)                    # tier 0 exceeded
    assert w.proto.liveness.tier >= 1
    w.advance(400)                  # past every tier
    assert w.proto.state == VaultState.SUSPECT


def test_heartbeat_restores_from_suspect():
    w = _world()
    w.advance(400)
    assert w.proto.state == VaultState.SUSPECT
    w.beat()
    assert w.proto.state == VaultState.ACTIVE


def test_final_ruling_supremacy_over_heartbeat():
    w = _world()
    w.advance(3)
    cid = w.file(w.guardians[0])
    w.rule(cid, "DECEASED", 3)
    try:
        w.beat()
        assert False, "heartbeat must not override a final ruling"
    except ProtocolViolation as pv:
        assert pv.reason == "FINAL_RULING_SUPREMACY"


def test_channel_violations_rejected():
    w = _world()
    # crypto event tagged LEGAL
    ev = Event(Channel.LEGAL, "principal", "heartbeat", 1, {"sig": b"x"})
    try:
        w.proto.process(ev)
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "CHANNEL_VIOLATION"
    # legal event tagged CRYPTO
    ev2 = Event(Channel.CRYPTO, "guardian-0", "filing", 1, {"case_kind": "contest"})
    try:
        w.proto.process(ev2)
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "CHANNEL_VIOLATION"


def test_no_transfer_without_final_ruling():
    w = _world()
    w.advance(3)
    try:
        w.proto.attempt_transfer("NO-CASE", w.full_quorum(), "heir",
                                 w.accept_sig(w.heirs[0], "NO-CASE"), w.day)
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "TRANSFER_NOT_PERMITTED_IN_STATE"


def test_window_gate_blocks_premature_transfer():
    w = _world()
    w.advance(3)
    cid = w.file(w.guardians[0])
    w.rule(cid, "DECEASED", 3)
    w.consent()
    try:
        w.transfer(cid)
        assert False, "window still open"
    except ProtocolViolation as pv:
        assert pv.reason == "CHALLENGE_WINDOW_OPEN"


def test_transfer_without_consent_rejected():
    w = _world()
    w.advance(3)
    cid = w.file(w.guardians[0])
    w.rule(cid, "DECEASED", 3)
    w.advance(w.proto.charter.challenge_window_days)
    try:
        w.transfer(cid)
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "HEIR_CONSENT_MISSING"


def test_emergency_freeze_time_bounded():
    w = _world()
    w.advance(3)
    cid = w.file(w.guardians[0])
    w.rule(cid, "DECEASED", 3)
    w.freeze()
    assert w.proto.state == VaultState.FROZEN
    ttl = w.proto.charter.emergency_freeze_ttl_days
    w.advance(ttl + 1)
    assert w.proto.state == VaultState.RULING_ESTABLISHED  # auto-thawed


def test_emergency_cannot_carry_outcome():
    w = _world()
    try:
        w.freeze(reason="outcome:DECEASED")
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "EMERGENCY_TRANSFER_FORBIDDEN"


def test_conflicting_final_ruling_rejected():
    w = _world()
    w.advance(3)
    cid = w.file(w.guardians[0])
    w.rule(cid, "DECEASED", 3)
    try:
        w.rule(cid, "ALIVE", 3)
        assert False, "conflicting FINAL must be refused"
    except ProtocolViolation as pv:
        assert pv.reason == "CONFLICTING_FINAL_RULING"


def test_appeal_exhaustion():
    w = _world()
    w.advance(3)
    cid = w.file(w.guardians[0])
    w.rule(cid, "DECEASED", 3)
    for _ in range(w.proto.charter.appeal_max):
        w.proto.court.appeal(w.proto.court.cases[cid])
        w.rule(cid, "DECEASED", 2)
    try:
        w.proto.court.appeal(w.proto.court.cases[cid])
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "APPEAL_EXHAUSTED"


def test_registry_hash_chain_intact():
    w = _world()
    w.advance(3)
    cid = w.file(w.guardians[0])
    w.rule(cid, "DECEASED", 1)
    w.rule(cid, "DECEASED", 3)
    assert w.proto.court.registry_intact()
    assert len(w.proto.court.registry) == 2


def test_revoked_root_unusable_after_succession():
    w = _world(params={"destroy": False})
    _happy_path(w)
    try:
        w.proto.vault.present_and_reconstruct(w.full_quorum())
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "REVOKED_ROOT"


def test_k_minus_1_shards_never_reconstruct():
    w = _world()
    w.advance(3)
    pres = {f"guardian-{i}": w.shard_truth[f"guardian-{i}"] for i in range(2)}
    try:
        w.proto.vault.present_and_reconstruct(pres)
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "INSUFFICIENT_VALID_SHARDS"


def test_nullity_rollback_path():
    w = _world(params={"destroy": False})
    cid = _happy_path(w)
    nh = w.nullity(cid, w.proto.final_ruling.hash)
    w.proto.attempt_rollback(nh, w.day)
    assert w.proto.state == VaultState.ROLLBACK_PENDING
    w.proto.resolve_rollback(True, w.day)
    assert w.proto.state == VaultState.ACTIVE
    assert w.proto.all_invariants_hold()


def test_rollback_requires_nullity_ruling():
    w = _world(params={"destroy": False})
    _happy_path(w)
    try:
        w.proto.attempt_rollback("FAKE-HASH", w.day)
        assert False
    except ProtocolViolation as pv:
        assert pv.reason == "NO_NULLITY_RULING"


def test_shard_diversity_jurisdictions():
    w = _world()
    jur = {g.jurisdiction for g in w.guardians}
    assert len(jur) >= 3, "guardians must span jurisdictions (F06)"
