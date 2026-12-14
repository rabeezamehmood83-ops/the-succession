"""The Succession -- protocol error taxonomy.

Design rule (FR-12): every guard failure carries the gray-area ID it
defends.  `GrayAreaViolation` is the base a caller can catch wholesale;
the specific subclasses let tests assert the exact guard that fired.
"""

from __future__ import annotations


class SuccessionError(Exception):
    """Base class for every protocol-level failure."""

    ga_id: str | None = None

    def __init__(self, message: str, ga_id: str | None = None):
        super().__init__(message)
        self.ga_id = ga_id or type(self).ga_id


class GrayAreaViolation(SuccessionError):
    """A guard rejected an action that would have violated the protocol.
    Always carries the gray-area ID it defends (FR-12)."""


class StateError(SuccessionError):
    """An action was attempted from a state that does not allow it."""


class CeremonyError(SuccessionError):
    """The key-reconstruction ceremony failed its checks."""


class LifeGapError(SuccessionError):
    """Theorem 1 as code: nobody may synthesize life-status from signals."""

    ga_id = "GA-13"


class StandingError(GrayAreaViolation):
    ga_id = "GA-01"


class JurisdictionError(GrayAreaViolation):
    ga_id = "GA-02"


class WarrantError(GrayAreaViolation):
    ga_id = "GA-03"


class ConsentError(GrayAreaViolation):
    ga_id = "GA-04"


class RefusalError(GrayAreaViolation):
    ga_id = "GA-05"


class RotationError(GrayAreaViolation):
    ga_id = "GA-06"


class SelectionError(GrayAreaViolation):
    ga_id = "GA-07"


class SchismError(GrayAreaViolation):
    ga_id = "GA-08"


class SeizureError(GrayAreaViolation):
    ga_id = "GA-09"


class EmergencyError(GrayAreaViolation):
    ga_id = "GA-10"


class RegressError(GrayAreaViolation):
    ga_id = "GA-11"


class DeadHandError(GrayAreaViolation):
    ga_id = "GA-12"


class PanelError(GrayAreaViolation):
    ga_id = "GA-14"


class AsymmetryError(GrayAreaViolation):
    ga_id = "GA-15"


class PersonhoodError(GrayAreaViolation):
    ga_id = "GA-16"


class CaptureError(GrayAreaViolation):
    ga_id = "GA-18"


class AnchorError(GrayAreaViolation):
    ga_id = "GA-19"


class RegisterPinError(GrayAreaViolation):
    ga_id = "GA-20"


class EvidenceError(GrayAreaViolation):
    ga_id = "GA-21"


class RelianceError(GrayAreaViolation):
    ga_id = "GA-22"
