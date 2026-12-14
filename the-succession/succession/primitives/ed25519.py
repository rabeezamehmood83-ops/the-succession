"""Pure-Python Ed25519 (RFC 8032) - compact reference implementation.

Scope and honesty:
  * Correct and deterministic, used only to make the reference protocol real.
  * NOT constant-time, NOT side-channel resistant, NOT for production keys.
  * Verified against RFC 8032 test vector 1 (public-key derivation) and
    round-trip sign/verify in tests/test_primitives.py.
"""

import hashlib

P = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493

IDENTITY = (0, 1, 1, 0)  # neutral element, extended coordinates (X, Y, Z, T)


def _sha512(data: bytes) -> bytes:
    return hashlib.sha512(data).digest()


def _inv(x: int) -> int:
    return pow(x, P - 2, P)


_I = pow(2, (P - 1) // 4, P)
_D = -121665 * _inv(121666) % P


def _xrecover(y: int) -> int:
    xx = (y * y - 1) * _inv(_D * y * y + 1)
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P != 0:
        x = (x * _I) % P
    if x % 2 != 0:
        x = P - x
    return x


_By = 4 * _inv(5) % P
_Bx = _xrecover(_By)
B = (_Bx % P, _By % P, 1, _Bx * _By % P)  # base point


def _edwards_add(p1: tuple, p2: tuple) -> tuple:
    """Unified addition on the twisted Edwards curve, extended coordinates."""
    x1, y1, z1, t1 = p1
    x2, y2, z2, t2 = p2
    a = ((y1 - x1) * (y2 - x2)) % P
    b = ((y1 + x1) * (y2 + x2)) % P
    c = (2 * t1 * t2 * _D) % P
    d = (2 * z1 * z2) % P
    e = b - a
    f = d - c
    g = d + c
    h = b + a
    return (e * f % P, g * h % P, f * g % P, e * h % P)


def _scalarmult(point: tuple, scalar: int) -> tuple:
    if scalar == 0:
        return IDENTITY
    q = _scalarmult(point, scalar >> 1)
    q = _edwards_add(q, q)
    if scalar & 1:
        q = _edwards_add(q, point)
    return q


def _encodepoint(point: tuple) -> bytes:
    x, y, z, _t = point
    zi = _inv(z)
    x = x * zi % P
    y = y * zi % P
    bits = [(y >> i) & 1 for i in range(255)] + [x & 1]
    return bytes(
        sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32)
    )


def _on_curve(point: tuple) -> bool:
    x, y, z, t = point
    return (
        z % P != 0
        and x * y % P == z * t % P
        and (y * y - x * x - z * z - _D * t * t) % P == 0
    )


def _decodepoint(data: bytes) -> tuple:
    y = int.from_bytes(data, "little") & ((1 << 255) - 1)
    sign = data[31] >> 7
    if y >= P:
        raise ValueError("point not on curve")
    x = _xrecover(y)
    if x & 1 != sign:
        x = P - x
    point = (x, y, 1, x * y % P)
    if not _on_curve(point):
        raise ValueError("point not on curve")
    return point


def _secret_expand(secret: bytes) -> tuple:
    if len(secret) != 32:
        raise ValueError("Ed25519 secret keys are 32 bytes")
    h = _sha512(secret)
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def public_key(secret: bytes) -> bytes:
    a, _prefix = _secret_expand(secret)
    return _encodepoint(_scalarmult(B, a))


def sign(secret: bytes, message: bytes) -> bytes:
    a, prefix = _secret_expand(secret)
    a_pub = _encodepoint(_scalarmult(B, a))
    r = int.from_bytes(_sha512(prefix + message), "little") % L
    r_enc = _encodepoint(_scalarmult(B, r))
    h = int.from_bytes(_sha512(r_enc + a_pub + message), "little") % L
    s = (r + h * a) % L
    return r_enc + s.to_bytes(32, "little")


def verify(public: bytes, message: bytes, signature: bytes) -> bool:
    if len(public) != 32 or len(signature) != 64:
        return False
    try:
        a_point = _decodepoint(public)
        r_point = _decodepoint(signature[:32])
    except (ValueError, ZeroDivisionError):
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= L:
        return False
    h = int.from_bytes(_sha512(signature[:32] + public + message), "little") % L
    left = _scalarmult(B, s)
    right = _edwards_add(r_point, _scalarmult(a_point, h))
    return _encodepoint(left) == _encodepoint(right)
