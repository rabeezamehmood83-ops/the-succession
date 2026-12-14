"""The Succession — cryptographic primitives (reference-grade).

Contents:
  * Shamir Secret Sharing over GF(P), P = secp256k1 field prime
  * Feldman-style verifiable commitments (g^a_i mod P) so any shareholder can
    independently verify a presented shard (INV7) — reference-grade: Z_p^*
    has composite order; production would use a prime-order group.
  * Ed25519 signatures (via `cryptography`) for actor authentication.
  * SHA-256 helpers for hash-linked ruling registry (F05/F13) and fingerprints.

The root secret is never stored by the protocol: `initialize()` discards it.
"""
import hashlib
from typing import Dict, List, Sequence, Tuple

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from .model import ProtocolViolation

P = 2**256 - 2**32 - 977          # secp256k1 base field prime (Shamir field)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _poly_eval(coeffs: Sequence[int], x: int) -> int:
    acc = 0
    for c in reversed(coeffs):
        acc = (acc * x + c) % P
    return acc


def make_shares(secret: int, k: int, n: int, rng) -> Tuple[List[Tuple[int, int]], List[int]]:
    """Split `secret` into n Shamir shares, threshold k. Returns (shares, coeffs)."""
    if not (0 < secret < P):
        raise ProtocolViolation("SECRET_OUT_OF_FIELD")
    if not (1 <= k <= n):
        raise ProtocolViolation("BAD_THRESHOLD")
    coeffs = [secret] + [rng.randrange(1, P) for _ in range(k - 1)]
    shares = [(i, _poly_eval(coeffs, i)) for i in range(1, n + 1)]
    return shares, coeffs  # full coefficient list; Feldman commits to ALL
    # (g^{a_0} reveals nothing about the secret — discrete log is hard)


def lagrange_at_zero(points: Sequence[Tuple[int, int]]) -> int:
    """Reconstruct f(0) from >= k (x, y) points with distinct x."""
    xs = [x for x, _ in points]
    if len(set(xs)) != len(xs):
        raise ProtocolViolation("DUPLICATE_SHARD_INDEX")
    total = 0
    for j, (xj, yj) in enumerate(points):
        num, den = 1, 1
        for m, (xm, _) in enumerate(points):
            if m == j:
                continue
            num = (num * (-xm)) % P
            den = (den * (xj - xm)) % P
        lj = num * pow(den, -1, P) % P
        total = (total + yj * lj) % P
    return total % P


def combine_shares(points: Sequence[Tuple[int, int]]) -> int:
    return lagrange_at_zero(points)


def share_commitment(x: int, y: int) -> str:
    """Hash commitment to one distributed share: H("x|y").

    ENGINEERING FINDING: naive Feldman VSS over Z_p^* is UNSOUND
    here — share values live in Z_p (the Lagrange field) while exponents of
    g live in Z_{p-1}, so g^{f(x) mod p} != prod_j (g^{a_j})^{x^j} whenever
    f(x) >= p. Sound algebraic VSS needs a prime-order group whose order
    EQUALS the Shamir field size. The reference implementation therefore uses
    hash commitments per share (binds exactly what was distributed; detects
    post-distribution tampering), plus the root fingerprint as the final
    algebraic backstop at reconstruction. Production upgrade path: Feldman/
    Pedersen over a prime-order group matched to the field.
    """
    return sha256(f"{x}|{y}".encode("utf-8"))


def verify_share(x: int, y: int, commitment: str) -> bool:
    """INV7: a presented share must match its published commitment."""
    return share_commitment(x, y) == commitment


def fingerprint_of(secret: int) -> str:
    """Public fingerprint of the root secret; used to verify reconstruction."""
    return sha256(str(secret).encode("utf-8"))


# ---------------------------------------------------------------- signatures
def generate_keypair():
    sk = Ed25519PrivateKey.generate()
    pk = sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return sk, pk


def sign(sk: Ed25519PrivateKey, msg: bytes) -> bytes:
    return sk.sign(msg)


def verify(pk_bytes: bytes, msg: bytes, sig: bytes) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(pk_bytes).verify(sig, msg)
        return True
    except (InvalidSignature, ValueError):
        return False


class KeyRing:
    """Simulation-side registry of actor keys. The protocol only ever holds
    public keys; private keys stay with their actors (including adversaries)."""

    def __init__(self):
        self._priv: Dict[str, object] = {}
        self.pub: Dict[str, bytes] = {}

    def create(self, actor_id: str):
        sk, pk = generate_keypair()
        self._priv[actor_id] = sk
        self.pub[actor_id] = pk
        return pk

    def sign_as(self, actor_id: str, msg: bytes) -> bytes:
        if actor_id not in self._priv:
            raise ProtocolViolation("UNKNOWN_SIGNER", actor_id)
        return sign(self._priv[actor_id], msg)

    def verify_as(self, actor_id: str, msg: bytes, sig: bytes) -> bool:
        if actor_id not in self.pub:
            return False
        return verify(self.pub[actor_id], msg, sig)
