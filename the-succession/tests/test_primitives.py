"""Tests for the zero-dependency primitives: Ed25519 and Shamir sharing."""

import unittest

from succession.primitives import ed25519, shamir
from succession.keys import Principal, canonical, sign_object, check_signature

# RFC 8032 test vector 1 (secret key / public key, empty message)
RFC_SECRET = bytes.fromhex(
    "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
)
RFC_PUBLIC = bytes.fromhex(
    "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
)


class TestEd25519(unittest.TestCase):
    def test_rfc8032_public_key_vector_1(self):
        self.assertEqual(ed25519.public_key(RFC_SECRET), RFC_PUBLIC)

    def test_sign_verify_roundtrip(self):
        secret = b"\x01" * 32
        pub = ed25519.public_key(secret)
        msg = canonical({"say": "the trust root moves"})
        sig = ed25519.sign(secret, msg)
        self.assertTrue(ed25519.verify(pub, msg, sig))

    def test_tampering_fails(self):
        secret = b"\x02" * 32
        pub = ed25519.public_key(secret)
        sig = ed25519.sign(secret, b"attack at dawn")
        self.assertFalse(ed25519.verify(pub, b"attack at dusk", sig))
        bad = bytearray(sig)
        bad[0] ^= 0x01
        self.assertFalse(ed25519.verify(pub, b"attack at dawn", bytes(bad)))

    def test_wrong_key_fails(self):
        sig = ed25519.sign(b"\x03" * 32, b"hello")
        other_pub = ed25519.public_key(b"\x04" * 32)
        self.assertFalse(ed25519.verify(other_pub, b"hello", sig))


class TestShamir(unittest.TestCase):
    def test_threshold_reconstruction(self):
        secret = 0x1234567890ABCDEF
        shares = shamir.split_secret(secret, threshold=3, num_shares=5)
        for combo in (
            [shares[0], shares[2], shares[4]],
            [shares[1], shares[2], shares[3]],
        ):
            self.assertEqual(shamir.combine_shares(combo), secret)

    def test_all_shares_reconstruct(self):
        secret = shamir.FIELD - 1
        shares = shamir.split_secret(secret, threshold=5, num_shares=7)
        self.assertEqual(shamir.combine_shares(shares[:5]), secret)

    def test_insufficient_shares_reveal_nothing(self):
        secret = 987654321
        shares = shamir.split_secret(secret, threshold=3, num_shares=5)
        # With fewer than `threshold` shares the interpolation yields some
        # value, but it is information-theoretically unlinked to the secret.
        guess = shamir.combine_shares(shares[:2])
        self.assertNotEqual(guess, secret)

    def test_duplicate_share_indices_rejected(self):
        shares = shamir.split_secret(42, threshold=2, num_shares=5)
        with self.assertRaises(ValueError):
            shamir.combine_shares([shares[0], shares[0]])


class TestCanonicalSigning(unittest.TestCase):
    def test_canonical_is_stable(self):
        a = canonical({"b": 1, "a": 2})
        b = canonical({"a": 2, "b": 1})
        self.assertEqual(a, b)

    def test_principal_sign_and_verify(self):
        p = Principal.generate("P-1", "HUMAN", "PK")
        obj = {"act": "arm", "epoch": 1}
        self.assertTrue(p.verify(obj, p.sign(obj)))
        self.assertFalse(p.verify({"act": "arm", "epoch": 2}, p.sign(obj)))


if __name__ == "__main__":
    unittest.main()
