"""Cryptographic primitives package (pure Python, zero dependencies).

Ed25519 here is a teaching-grade reference implementation - see the module
docstring of `ed25519` before using anything in production.
"""

from . import ed25519, shamir

__all__ = ["ed25519", "shamir"]
