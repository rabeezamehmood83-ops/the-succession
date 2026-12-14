"""Shamir secret sharing over the Mersenne prime field GF(2^127 - 1).

Used to split the epoch succession key among guardians: any `threshold`
shares reconstruct it; fewer reveal nothing (information-theoretically).
Zero dependencies; randomness comes from `secrets`.
"""

import secrets

FIELD = 2**127 - 1
MAX_SECRET_BYTES = 15  # 15 bytes = 120 bits, always below FIELD


def split_secret(secret_int: int, threshold: int, num_shares: int) -> list:
    """Return [(x, y), ...] Shamir shares with y = f(x), f(0) = secret_int."""
    if not 1 <= threshold <= num_shares:
        raise ValueError("need 1 <= threshold <= num_shares")
    if not 0 <= secret_int < FIELD:
        raise ValueError("secret out of field range")
    coeffs = [secret_int] + [secrets.randbelow(FIELD) for _ in range(threshold - 1)]
    shares = []
    for x in range(1, num_shares + 1):
        y = 0
        for c in reversed(coeffs):  # Horner evaluation
            y = (y * x + c) % FIELD
        shares.append((x, y))
    return shares


def combine_shares(shares: list) -> int:
    """Lagrange interpolation at x = 0. Requires `threshold` distinct shares."""
    xs = [x for x, _ in shares]
    if len(xs) != len(set(xs)):
        raise ValueError("duplicate share indices")
    secret = 0
    for i, (xi, yi) in enumerate(shares):
        num, den = 1, 1
        for j, (xj, _) in enumerate(shares):
            if i == j:
                continue
            num = num * (-xj) % FIELD
            den = den * (xi - xj) % FIELD
        lagrange = num * pow(den, FIELD - 2, FIELD) % FIELD
        secret = (secret + yi * lagrange) % FIELD
    return secret
