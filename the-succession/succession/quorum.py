"""The Succession -- guardian quorum (GA-02, GA-06, GA-07, GA-08).

Threshold authorization over protocol payloads, with:

- duplicate seat claims rejected at construction (GA-08),
- a jurisdiction diversity floor (GA-02),
- bounded rotation per epoch (GA-06, Ship-of-Theseus),
- threshold checks that verify every signature under the member's
  registered key and count CURRENT members only (GA-07),
- selection identity and quorum root written to the hash-chained log.

The succession log lives here too (it is the quorum's memory as much as
the engine's): `SuccessionLog` is re-exported from succession.log.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List

from .errors import (JurisdictionError, RotationError, SchismError,
                     SelectionError)
from .keys import Principal
from .log import SuccessionLog  # noqa: F401  (re-exported; see module doc)

__all__ = ["Guardian", "Quorum", "QuorumPolicy", "SuccessionLog"]


class QuorumPolicy:
    """The structural rules a quorum is built and kept under."""

    def __init__(self, threshold: int = 3, min_jurisdictions: int = 2,
                 rotation_per_epoch: int = 1) -> None:
        self.threshold = threshold
        self.min_jurisdictions = min_jurisdictions
        self.rotation_per_epoch = rotation_per_epoch


class Guardian:
    """One seated guardian: a Principal plus its seat."""

    def __init__(self, principal: Principal) -> None:
        self.principal = principal

    @property
    def guardian_id(self) -> str:
        return self.principal.principal_id

    @property
    def jurisdiction(self) -> str:
        return self.principal.jurisdiction


class Quorum:
    """A threshold body of guardians with structural capture defenses."""

    def __init__(self, members: List[Guardian], policy: QuorumPolicy,
                 selector_id: str, log=None) -> None:
        if not members:
            raise SelectionError("a quorum needs at least one guardian",
                                 ga_id="GA-07")
        if policy.threshold < 1 or policy.threshold > len(members):
            raise SelectionError(
                f"threshold {policy.threshold} impossible for "
                f"{len(members)} guardians (GA-07)", ga_id="GA-07")
        ids = [g.guardian_id for g in members]
        if len(ids) != len(set(ids)):
            raise SchismError(
                "duplicate seat claim: one principal holds two seats "
                "(GA-08)", ga_id="GA-08")
        pubs = [g.principal.public for g in members]
        if len(pubs) != len(set(pubs)):
            raise SchismError(
                "duplicate seat claim: one key holds two seats (GA-08)",
                ga_id="GA-08")
        jurisdictions = {g.jurisdiction for g in members}
        if len(jurisdictions) < policy.min_jurisdictions:
            raise JurisdictionError(
                f"quorum spans {len(jurisdictions)} jurisdiction(s); "
                f"diversity floor is {policy.min_jurisdictions} "
                f"(GA-02)", ga_id="GA-02")

        self.members = list(members)
        self.policy = policy
        self.selector_id = selector_id
        self._log = log
        if log is not None:
            log.append("quorum-selected",
                       {"members": sorted(ids),
                        "quorum_root": self.quorum_root(),
                        "threshold": policy.threshold,
                        "selector": selector_id}, 0)

    # -- helpers ---------------------------------------------------------
    def _by_id(self, guardian_id: str):
        for g in self.members:
            if g.guardian_id == guardian_id:
                return g
        return None

    def quorum_root(self) -> str:
        """Merkle-style root over sorted member public keys."""
        blob = json.dumps(
            sorted(g.principal.public.hex() for g in self.members),
            sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(blob).hexdigest()

    # -- GA-07: threshold evidence ----------------------------------------
    def require_threshold(self, payload, signatures: Dict[str, bytes]) -> Dict:
        """Verify guardian signatures over `payload` and enforce the
        threshold.  Non-members and bad signatures never count (GA-07);
        the returned dict is the threshold evidence written to the log."""
        weight = 0
        for guardian_id, signature in signatures.items():
            member = self._by_id(guardian_id)
            if member is None:
                raise SelectionError(
                    f"signature from '{guardian_id}' who holds no seat "
                    f"in the quorum (GA-07)", ga_id="GA-07")
            if not member.principal.verify(payload, signature):
                raise SelectionError(
                    f"signature from '{guardian_id}' does not verify "
                    f"under the seated key (GA-07)", ga_id="GA-07")
            weight += 1
        if weight < self.policy.threshold:
            raise SelectionError(
                f"threshold not met: {weight} valid signatures, "
                f"threshold {self.policy.threshold} (GA-07)",
                ga_id="GA-07")
        evidence = {"weight": weight, "threshold": self.policy.threshold}
        if self._log is not None:
            self._log.append("threshold-met",
                             dict(evidence,
                                  signers=sorted(signatures)), 0)
        return evidence

    # -- GA-06: Ship-of-Theseus rotation bound -----------------------------
    def validate_rotation(self, old_members: List[Guardian],
                          new_members: List[Guardian]) -> None:
        old_ids = {g.guardian_id for g in old_members}
        new_ids = {g.guardian_id for g in new_members}
        leaving = old_ids - new_ids
        if len(leaving) > self.policy.rotation_per_epoch:
            raise RotationError(
                f"{len(leaving)} guardians would leave in one epoch; "
                f"the rotation bound is "
                f"{self.policy.rotation_per_epoch} (GA-06). Larger "
                f"changes force a new arm/challenge cycle.",
                ga_id="GA-06")
        pubs = [g.principal.public for g in new_members]
        if len(pubs) != len(set(pubs)):
            raise SchismError("duplicate seat claim after rotation "
                              "(GA-08)", ga_id="GA-08")
        ids = [g.guardian_id for g in new_members]
        if len(ids) != len(set(ids)):
            raise SchismError("duplicate seat id after rotation (GA-08)",
                              ga_id="GA-08")
        jurisdictions = {g.jurisdiction for g in new_members}
        if len(jurisdictions) < self.policy.min_jurisdictions:
            raise JurisdictionError(
                "rotation would break the jurisdiction diversity floor "
                "(GA-02)", ga_id="GA-02")
        if self._log is not None:
            self._log.append("rotation-validated",
                             {"leaving": sorted(leaving)}, 0)
