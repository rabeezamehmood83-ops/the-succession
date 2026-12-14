"""The Succession -- liveness signals and Theorem 1 as code (GA-13).

Liveness signals are observable and cryptographically verifiable:
signed heartbeats arrive or lapse.  They are also, by theorem, USELESS
as a source of lawful life-status:

    Liveness is cryptographic.  Life is legal.

`derive_life_status` is the trapdoor the protocol refuses to build: it
accepts any liveness record -- even a perfect one -- and raises
LifeGapError, always.  There is no code path from signals to a
life-status anywhere in this package; `RulingOracle`
(succession/life.py) is the only lawful source.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from .errors import LifeGapError
from .keys import check_signature

PERFECT_SCORE_SIGNALS = 20  # observations for a liveness_score of 1.0


@dataclass
class LivenessSignal:
    """A signed, nonce-bound heartbeat from (or about) a principal."""

    principal_id: str
    epoch: int
    tick: int
    nonce: bytes
    signature: bytes

    def payload(self) -> Dict:
        """The canonical object the signature commits to (no signature)."""
        return {
            "principal_id": self.principal_id,
            "epoch": self.epoch,
            "tick": self.tick,
            "nonce": self.nonce.hex(),
        }


@dataclass
class LivenessSnapshot:
    """What the monitor observed.  NOTE: this is evidence about keys,
    not about life.  It exists to be shown to a court, never to replace
    one."""

    principal_id: str
    signals_seen: int = 0
    first_tick: int | None = None
    last_tick: int | None = None
    liveness_score: float = 0.0
    labels: Dict[str, bool] = field(default_factory=dict)


class LivenessMonitor:
    """Collects and verifies signed liveness signals (Pillar II input,
    never Pillar II output)."""

    def __init__(self, max_age_ticks: int = 10) -> None:
        self.max_age_ticks = max_age_ticks
        self._records: Dict[str, List[LivenessSignal]] = {}

    def observe(self, signal: LivenessSignal, public: bytes,
                now_tick: int) -> bool:
        """Verify and record a signal.  Returns False for forged or
        stale signals -- they are evidence of attack, not of life."""
        if not check_signature(public, signal.payload(), signal.signature):
            return False
        if abs(now_tick - signal.tick) > self.max_age_ticks:
            # Too old -- or dated in the future.  Either way this is
            # evidence of tampering, not of life.
            return False
        self._records.setdefault(signal.principal_id, []).append(signal)
        return True

    def snapshot(self, principal_id: str) -> LivenessSnapshot:
        signals = self._records.get(principal_id, [])
        ticks = [s.tick for s in signals]
        return LivenessSnapshot(
            principal_id=principal_id,
            signals_seen=len(signals),
            first_tick=min(ticks) if ticks else None,
            last_tick=max(ticks) if ticks else None,
            liveness_score=min(1.0, len(signals) / PERFECT_SCORE_SIGNALS),
        )


def derive_life_status(record) -> None:
    """NEVER returns.  Theorem 1 (Liveness/Life Gap): no function of
    cryptographic liveness signals entails lawful life-status under any
    legal order.  Any protocol that substitutes signals for rulings
    fails in one of two predictable modes -- wrongful succession of the
    living, or indefinite retention by the dead (GA-13)."""
    raise LifeGapError(
        "Theorem 1 (Liveness/Life Gap): life-status transitions are "
        "institutional rulings, not computable derivations. Refusing to "
        "synthesize a ruling from liveness signals (GA-13). "
        f"(Observed record: {record!r})")
