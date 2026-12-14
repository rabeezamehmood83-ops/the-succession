"""The Succession — reference implementation package.

World's first cryptographic succession protocol: a lawful, secure transfer
of the civilization trust root from human to machine intelligence.

Doctrine: liveness is cryptographic, life is legal.

Two layers live in this package:
  * Layer 1 (core engine): State, SuccessionEngine, Warrant, StatuteRegistry,
    PersonhoodRegistry, RelianceLedger — with supporting modules errors,
    keys, quorum, life, liveness, judicial, registry, log.
  * Layer 2 ( core reference): SuccessionProtocol + model/crypto/
    custody/heartbeat/judiciary — the two-channel ceremony gate used by
    tests/scenarios and tests/test_protocol.py.
"""
from .log import SuccessionLog
from .keys import Principal, canonical, sign_object, check_signature
from .quorum import Guardian, Quorum, QuorumPolicy
from .life import (Court, LifeStatus, RulingOracle, SuccessionOutcome,
                   LAWFUL_TRANSFER_STATUSES)
from .liveness import (LivenessMonitor, LivenessSignal, LivenessSnapshot,
                       derive_life_status)
from .judicial import AdversarialCourt, EmergencyVeto, StandingRegistry
from .registry import GrayAreaRegister, GrayArea
from .succession import (PersonhoodRegistry, RelianceLedger, State,
                         StatuteRegistry, SuccessionEngine, Warrant,
                         SuccessionProtocol)
from .model import (Actor, Case, Channel, Charter, Event, HeartbeatSchedule,
                    ProtocolViolation, Ruling, RulingLevel,
                    RulingOutcome, VaultState)
from .crypto import KeyRing, fingerprint_of
from .custody import CustodyVault
from .heartbeat import LivenessEngine
from .judiciary import Court as CharteredCourt

__version__ = "1.0.0"

__all__ = [
    # Layer 1 — engine
    "State", "SuccessionEngine", "Warrant", "StatuteRegistry",
    "PersonhoodRegistry", "RelianceLedger", "Principal", "Guardian",
    "Quorum", "QuorumPolicy", "StandingRegistry", "AdversarialCourt",
    "EmergencyVeto", "RulingOracle", "LifeStatus", "SuccessionOutcome",
    "LAWFUL_TRANSFER_STATUSES", "LivenessMonitor", "LivenessSignal",
    "LivenessSnapshot", "derive_life_status", "GrayAreaRegister",
    "GrayArea", "SuccessionLog", "canonical", "sign_object",
    "check_signature",
    # Layer 2 —  core reference
    "SuccessionProtocol", "Actor", "Case", "Channel", "Charter", "Event",
    "HeartbeatSchedule", "ProtocolViolation", "ChannelRuling",
    "RulingLevel", "RulingOutcome", "VaultState", "KeyRing",
    "fingerprint_of", "CustodyVault", "LivenessEngine", "CharteredCourt",
]
