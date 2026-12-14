"""Keys, principals and canonical signing for The Succession.

A `Principal` is any actor that can hold keys: a human council, an AI system,
a court, a statutory officer. The protocol treats them asymmetrically
elsewhere; here they are just key holders.
"""

import json
import secrets
from dataclasses import dataclass, field

from . import primitives
from .primitives import ed25519

HUMAN = "HUMAN"
AI_SYSTEM = "AI_SYSTEM"
INSTITUTION = "INSTITUTION"


def canonical(obj) -> bytes:
    """Canonical JSON bytes - the one encoding everything is signed over."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sign_object(secret: bytes, obj) -> bytes:
    return ed25519.sign(secret, canonical(obj))


def check_signature(public: bytes, obj, signature: bytes) -> bool:
    return ed25519.verify(public, canonical(obj), signature)


@dataclass
class Principal:
    principal_id: str
    kind: str  # HUMAN | AI_SYSTEM | INSTITUTION
    jurisdiction: str
    secret: bytes = field(repr=False)
    public: bytes = field(repr=False)

    @classmethod
    def generate(cls, principal_id: str, kind: str, jurisdiction: str) -> "Principal":
        secret = secrets.token_bytes(32)
        return cls(
            principal_id=principal_id,
            kind=kind,
            jurisdiction=jurisdiction,
            secret=secret,
            public=ed25519.public_key(secret),
        )

    def sign(self, obj) -> bytes:
        return sign_object(self.secret, obj)

    def verify(self, obj, signature: bytes) -> bool:
        return check_signature(self.public, obj, signature)


def new_nonce(nbytes: int = 16) -> bytes:
    return secrets.token_bytes(nbytes)
