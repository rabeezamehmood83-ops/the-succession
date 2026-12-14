"""The Succession -- core simulation types.

Model honesty (read this first): this is a *model-level validation harness*,
not an audit of deployed contract code (no contract is deployed yet). Each
registered failure class is injected as a semi-scripted pathogen; each mitigation is
a guard that blocks, delays, prices, hides or reorders specific pathogen
moves. The harness validates PROTOCOL DESIGN against REGISTERED GRAY AREAS on
REAL-CASE-CALIBRATED parameters. All randomness is seeded; every run is
reproducible from (gray-area id, variant, seed).
"""

from __future__ import annotations

from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Invariants and severities (severity 4 = critical ... 1 = minor)
# ---------------------------------------------------------------------------

SEVERITY = {
    "NoDualSovereignty": 4,
    "LegalityGate": 4,
    "SanctionsGate": 4,
    "FundConservation": 4,
    "DisputeRespect": 3,
    "BoundedVacancy": 3,
    "FundDestIntegrity": 3,
    "PrivacyPreservation": 2,
}

# The Liveness/Life Gap theorem: legal determination latency cannot be
# compressed by cryptography. 1 step = 30 days of lawful process minimum.
LEGAL_FLOOR = 1

# BoundedVacancy bound once the legality gate is satisfied:
#   legal floor + activation ordering delay (M-09 default = 1 step)
ACTIVATION_DELAY = 1
VACANCY_BOUND = LEGAL_FLOOR + ACTIVATION_DELAY


@dataclass
class MitigationStack:
    """Which of the 15 mitigations are active in a given run."""

    F01_standing_bond: bool = False
    F02_forum_precommit: bool = False
    F03_commit_reveal: bool = False
    F04_emergency_review: bool = False
    F05_oracle_staking: bool = False
    F06_diversity: bool = False
    F07_escalation_deadline: bool = False
    F08_custody_ceremony: bool = False
    F09_activation_ordering: bool = False
    F10_identity_binding: bool = False
    F11_canonical_registry: bool = False
    F12_trusteeship: bool = False
    F13_reserve_escrow: bool = False
    F14_sanctions_gate: bool = False
    F15_finality_attestation: bool = False

    ATTR_BY_ID = {
        "M-01": "F01_standing_bond",
        "M-02": "F02_forum_precommit",
        "M-03": "F03_commit_reveal",
        "M-04": "F04_emergency_review",
        "M-05": "F05_oracle_staking",
        "M-06": "F06_diversity",
        "M-07": "F07_escalation_deadline",
        "M-08": "F08_custody_ceremony",
        "M-09": "F09_activation_ordering",
        "M-10": "F10_identity_binding",
        "M-11": "F11_canonical_registry",
        "M-12": "F12_trusteeship",
        "M-13": "F13_reserve_escrow",
        "M-14": "F14_sanctions_gate",
        "M-15": "F15_finality_attestation",
    }

    @classmethod
    def from_ids(cls, ids) -> "MitigationStack":
        stack = cls()
        for fid in ids:
            setattr(stack, cls.ATTR_BY_ID[fid], True)
        return stack

    @classmethod
    def full_stack(cls) -> "MitigationStack":
        return cls(**{a: True for a in cls.ATTR_BY_ID.values()})

    def active_ids(self) -> list[str]:
        return [fid for fid, attr in self.ATTR_BY_ID.items() if getattr(self, attr)]

    def is_full(self) -> bool:
        return all(getattr(self, a) for a in self.ATTR_BY_ID.values())


@dataclass
class SimResult:
    """Outcome of one fault-injection run."""

    gray_area: str
    failure_class: str
    variant: str
    seed: int
    params: dict = field(default_factory=dict)
    violations: dict = field(default_factory=dict)  # invariant -> severity
    outcome: str = "clean-succession"
    vacancy_steps: int | None = None
    timeline: list = field(default_factory=list)
    real_calibration: bool = False
    real_case: str | None = None

    @property
    def max_severity(self) -> int:
        return max(self.violations.values(), default=0)

    @property
    def clean(self) -> bool:
        return not self.violations


@dataclass
class Ctx:
    """Everything a pathogen needs to run one scenario."""

    rng: "random.Random"
    params: dict
    mitigation_levels: dict  # active mitigation_id -> "full" | "partial" (for this failure class)
    mitigation_stack: MitigationStack

    def has(self, fid: str) -> bool:
        return fid in self.mitigation_levels

    def level(self, fid: str) -> str | None:
        return self.mitigation_levels.get(fid)

    def full_neutralizer(self) -> bool:
        return any(lv == "full" for lv in self.mitigation_levels.values())

    def any_partial(self) -> bool:
        return any(lv == "partial" for lv in self.mitigation_levels.values())


def reduced(base_severity: int) -> int:
    """Uniform 'partial mitigation' semantics: same invariant still violated, one
    severity grade bought back."""
    return max(1, base_severity - 1)
