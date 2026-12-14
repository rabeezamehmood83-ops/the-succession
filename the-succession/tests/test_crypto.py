"""Unit tests — cryptographic primitives (Shamir, Feldman VSS, Ed25519)."""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from succession.crypto import (  # noqa: E402
    P,
    KeyRing,
    combine_shares,
    fingerprint_of,
    make_shares,
    share_commitment,
    verify_share,
)
from succession.model import ProtocolViolation  # noqa: E402


def test_shamir_roundtrip_100_random_secrets():
    rng = random.Random(42)
    for i in range(100):
        secret = rng.randrange(1, P)
        shares, _ = make_shares(secret, 3, 5, rng)
        assert combine_shares(shares[:3]) == secret


def test_threshold_semantics_k_minus_1_insufficient():
    rng = random.Random(7)
    for _ in range(50):
        secret = rng.randrange(1, P)
        shares, _ = make_shares(secret, 3, 5, rng)
        assert combine_shares(shares[:2]) != secret  # with overwhelming prob


def test_any_k_subset_reconstructs():
    rng = random.Random(11)
    secret = rng.randrange(1, P)
    shares, _ = make_shares(secret, 3, 5, rng)
    for drop in range(3):
        assert combine_shares(shares[drop:drop + 3]) == secret


def test_share_commitment_binds_exact_share():
    c = share_commitment(1, 12345)
    assert verify_share(1, 12345, c)
    assert not verify_share(1, 12346, c)      # tampered value
    assert not verify_share(2, 12345, c)      # wrong index


def test_share_commitment_rejects_tampered_share():
    rng = random.Random(17)
    secret = rng.randrange(1, P)
    shares, _ = make_shares(secret, 3, 5, rng)
    x, y = shares[0]
    assert verify_share(x, y, share_commitment(x, y))
    assert not verify_share(x, (y + 1) % P, share_commitment(x, y))


def test_generation_rotation_invalidates_commitments():
    rng = random.Random(19)
    secret = rng.randrange(1, P)
    shares1, _ = make_shares(secret, 3, 5, rng)   # generation 1
    shares2, _ = make_shares(secret, 3, 5, rng)   # fresh generation, same root
    c1 = [share_commitment(x, y) for x, y in shares1]
    c2 = [share_commitment(x, y) for x, y in shares2]
    assert c1 != c2
    for (x, y) in shares1:
        assert share_commitment(x, y) in c1
        assert share_commitment(x, y) not in c2


def test_secret_out_of_field_rejected():
    try:
        make_shares(P + 1, 2, 3, random.Random(1))
        assert False, "expected ProtocolViolation"
    except ProtocolViolation as pv:
        assert pv.reason == "SECRET_OUT_OF_FIELD"


def test_bad_threshold_rejected():
    try:
        make_shares(12345, 5, 3, random.Random(1))
        assert False, "expected ProtocolViolation"
    except ProtocolViolation as pv:
        assert pv.reason == "BAD_THRESHOLD"


def test_duplicate_share_indices_rejected():
    try:
        combine_shares([(1, 100), (1, 200), (2, 300)])
        assert False, "expected ProtocolViolation"
    except ProtocolViolation as pv:
        assert pv.reason == "DUPLICATE_SHARD_INDEX"


def test_ed25519_sign_verify():
    ring = KeyRing()
    ring.create("alice")
    msg = b"heartbeat|day-1"
    sig = ring.sign_as("alice", msg)
    assert ring.verify_as("alice", msg, sig)


def test_ed25519_forgery_rejected():
    ring = KeyRing()
    ring.create("alice")
    ring.create("mallory")
    msg = b"heartbeat|day-1"
    bad = ring.sign_as("mallory", msg)
    assert not ring.verify_as("alice", msg, bad)
    assert not ring.verify_as("alice", msg + b"x", ring.sign_as("alice", msg))


def test_unknown_signer_rejected():
    ring = KeyRing()
    try:
        ring.sign_as("ghost", b"x")
        assert False, "expected ProtocolViolation"
    except ProtocolViolation as pv:
        assert pv.reason == "UNKNOWN_SIGNER"


def test_fingerprint_stable_and_binding():
    assert fingerprint_of(12345) == fingerprint_of(12345)
    assert fingerprint_of(12345) != fingerprint_of(12346)
