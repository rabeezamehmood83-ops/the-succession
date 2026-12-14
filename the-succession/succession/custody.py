"""The Succession — custody vault (crypto channel only).

Holds *no* root secret. Shards live with guardians; commitments live on the
registry. Guarantees:
  INV4  reconstruction requires >= k commitment-verified distinct shards
  INV7  every presented share is checked against its hash commitment
  INV9  generations are monotonic; stale-generation shards are rejected
  F08   revocation registry: after succession the old root is unusable
        even with a full quorum of shards (no silent rollback, INV2)
  G07   optional escrow shard released only under dual control
        (chartered court order hash AND heir signature)
"""
from typing import Dict, List, Optional, Tuple

from .crypto import (
    P,
    combine_shares,
    fingerprint_of,
    make_shares,
    share_commitment,
    verify_share,
)
from .model import Charter, ProtocolViolation


class CustodyVault:
    def __init__(self, charter: Charter, rng):
        self.charter = charter
        self.rng = rng
        self.generation = charter.generation
        self.fingerprint: Optional[str] = None
        self.commitments: Dict[str, str] = {}             # gid/escrow -> H(x|y)
        self.shard_map: Dict[str, Tuple[int, int]] = {}   # guardian_id -> (x, y)
        self.retired_commitments: List[Dict[str, str]] = []  # INV9 memory
        self.revocation_record: Optional[Dict] = None     # F08
        self.shards_destroyed = False
        self.escrow_share: Optional[Tuple[int, int]] = None
        self.escrow_emptied = False

    # ------------------------------------------------------------- lifecycle
    def initialize(self, root_secret: int, guardian_ids: List[str]) -> None:
        k, n = self.charter.k, self.charter.n
        if len(guardian_ids) != n:
            raise ProtocolViolation("GUARDIAN_COUNT_MISMATCH")
        shares, coeffs = make_shares(root_secret, k, n, self.rng)
        self.shard_map = {gid: (x, y) for (x, y), gid in zip(shares, guardian_ids)}
        self.commitments = {gid: share_commitment(x, y)
                            for gid, (x, y) in self.shard_map.items()}
        self.fingerprint = fingerprint_of(root_secret)
        # Escrow share (F07/G07): an (n+1)-th evaluation of the same polynomial,
        # held under dual control. Only computed, never distributed openly.
        if self.charter.escrow_shard:
            x_esc = n + 1
            y_esc = sum(c * pow(x_esc, i, P) for i, c in enumerate(coeffs)) % P
            self.escrow_share = (x_esc, y_esc)
            self.commitments["escrow"] = share_commitment(x_esc, y_esc)

    # ------------------------------------------------------------ escrow F07
    def set_escrow_share(self, share: Tuple[int, int]) -> None:
        self.escrow_share = share

    def release_escrow(self, court_order_hash: str, heir_sig_ok: bool) -> Tuple[int, int]:
        """Dual control: BOTH a chartered court order and the heir's signature."""
        if not self.charter.escrow_shard:
            raise ProtocolViolation("ESCROW_NOT_CHARTERED")
        if self.escrow_emptied or self.escrow_share is None:
            raise ProtocolViolation("ESCROW_EMPTY")
        if not court_order_hash or not heir_sig_ok:
            raise ProtocolViolation("ESCROW_DUAL_CONTROL_FAILED")
        self.escrow_emptied = True
        return self.escrow_share

    # ------------------------------------------------------- reconstruction
    def present_and_reconstruct(self, presentations: Dict[str, Tuple[int, int]]) -> int:
        """Reconstruct the root from presented shards. Every shard is verified
        against the *current-generation* commitments (INV7/INV9)."""
        if self.revocation_record is not None:
            raise ProtocolViolation("REVOKED_ROOT", "F08 revocation registry")
        if self.shards_destroyed:
            raise ProtocolViolation("SHARDS_DESTROYED")
        valid: List[Tuple[int, int]] = []
        stale_hit = False
        for gid, (x, y) in presentations.items():
            # The commitments are the source of truth — not the roster. A
            # presented share counts only if it matches its published hash
            # commitment (INV7), including the escrow slot (F07).
            if gid not in self.commitments:
                continue
            if not verify_share(x, y, self.commitments[gid]):
                if any(old.get(gid) == share_commitment(x, y)
                       for old in self.retired_commitments):
                    stale_hit = True
                continue
            valid.append((x, y))
        seen = set()
        distinct: List[Tuple[int, int]] = []
        for x, y in valid:
            if x not in seen:
                seen.add(x)
                distinct.append((x, y))
        if len(distinct) >= self.charter.k:
            root = combine_shares(distinct[: self.charter.k])
            if fingerprint_of(root) != self.fingerprint:
                raise ProtocolViolation("FINGERPRINT_MISMATCH")
            return root
        reason = "STALE_GENERATION_SHARD" if stale_hit else "INSUFFICIENT_VALID_SHARDS"
        raise ProtocolViolation(reason, f"have={len(distinct)} need={self.charter.k}")

    # ------------------------------------------------------------ reshard F07
    def reshard(self, root_secret: int, new_charter: Charter, guardian_ids: List[str]) -> None:
        """Rotate the root into a new generation (INV9: monotonic generation)."""
        if new_charter.generation <= self.generation:
            raise ProtocolViolation("GENERATION_NON_MONOTONIC")
        self.retired_commitments.append(self.commitments)
        self.charter = new_charter
        self.generation = new_charter.generation
        k, n = new_charter.k, new_charter.n
        shares, coeffs = make_shares(root_secret, k, n, self.rng)
        self.shard_map = {gid: (x, y) for (x, y), gid in zip(shares, guardian_ids)}
        self.commitments = {gid: share_commitment(x, y)
                            for gid, (x, y) in self.shard_map.items()}
        if new_charter.escrow_shard:
            x_esc = n + 1
            y_esc = sum(c * pow(x_esc, i, P) for i, c in enumerate(coeffs)) % P
            self.escrow_share = (x_esc, y_esc)
            self.escrow_emptied = False
            self.commitments["escrow"] = share_commitment(x_esc, y_esc)

    # ------------------------------------------------------------ revoke F08
    def revoke(self, ruling_hash: str, day: int) -> None:
        self.revocation_record = {
            "old_fingerprint": self.fingerprint,
            "ruling_hash": ruling_hash,
            "day": day,
        }
        if self.charter.destroy_shards_on_succession:
            self.shards_destroyed = True
            self.shard_map = {}

    def unrevoke(self) -> None:
        """Only reachable through a granted nullity (INV2 path)."""
        if self.shards_destroyed:
            raise ProtocolViolation("IRREVERSIBLE_SHARDS_DESTROYED")
        self.revocation_record = None
