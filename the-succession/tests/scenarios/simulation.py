"""The Succession — scenario simulation engine.

World = one protocol instance plus actors, a clock and adversary helpers.
Each gray-area register entry maps to a scenario function gXX_*(world, p).
The runner multiplies each entry's parameter grid (drawn from real-case data)
into hundreds of deterministic executions and checks invariants after every
step. Real-case anchors come from register/real_cases.json.
"""
import random
from typing import Dict, List, Optional, Tuple

from succession import (
    Actor,
    Channel,
    Charter,
    Event,
    KeyRing,
    ProtocolViolation,
    Ruling,
    RulingLevel,
    RulingOutcome,
    SuccessionProtocol,
    VaultState,
    fingerprint_of,
)

P = 2**256 - 2**32 - 977
SILENCE_YEARS = 15          # G06: Satoshi-scale dormancy
JENNENS_YEARS = 117         # G16: longest estate litigation on record


class World:
    """One deterministic protocol universe."""

    def __init__(self, seed: int, params: Dict, entry: Dict):
        self.rng = random.Random(seed)
        self.entry = entry
        self.params = params
        self.day = 0
        self.keys = KeyRing()
        self.checks: List[Tuple[str, bool, str]] = []

        k, n = params["k"], params["k"] + 2
        defaults = entry.get("defaults", {})
        self.principal = Actor("principal", "principal", "PK", "human")
        self.heirs = [Actor("heir", "heir", "PK",
                            defaults.get("heir_kind", "human"),
                            birth_day=defaults.get("heir_birth_day", 0))]
        if defaults.get("extra_heirs"):
            self.heirs += [Actor("heir-2", "heir", "PK", "human"),
                           Actor("heir-3", "heir", "PK", "human")]
        self.guardians = [Actor(f"guardian-{i}", "guardian",
                                ["PK", "AE", "SG", "KY", "DE", "US", "CH"][i % 7],
                                "human") for i in range(n)]
        self.judges = [Actor(f"judge-{i}", "judge", "PK", "human") for i in range(7)]
        self.officer = Actor("officer", "officer", "PK", "institution")
        self.stranger = Actor("stranger", "stranger", "PK", "human")
        for a in [self.principal, self.officer, self.stranger,
                  *self.heirs, *self.guardians, *self.judges]:
            self.keys.create(a.id)

        self.charter = Charter(
            id=f"CH-{entry['id']}", jurisdiction="PK", k=k, n=n,
            heirs=[h.id for h in self.heirs],
            ai_successor_allowed=defaults.get("ai_successor_allowed", True),
            heir_competence_age=defaults.get("heir_competence_age", 0),
            destroy_shards_on_succession=params["destroy"],
            escrow_shard=params["escrow"],
        )
        self.proto = SuccessionProtocol(
            self.charter, self.principal, self.heirs, self.guardians,
            self.judges, self.keys, self.rng, now=0,
            extras=[self.officer, self.stranger])
        self.shard_truth = dict(self.proto.vault.shard_map)
        self.check_invariants()

    def spawn(self, overrides: Dict) -> "World":
        """A parallel world with tweaked entry defaults (same params)."""
        entry = {**self.entry, "defaults": {**self.entry.get("defaults", {}),
                                            **overrides}}
        return World(int(self.rng.random() * 2**31), self.params, entry)

    # ------------------------------------------------------------- helpers
    def advance(self, days: int = 1) -> None:
        for _ in range(days):
            self.day += 1
            self.proto.tick(self.day)
        self.check_invariants()

    def beat(self) -> None:
        msg = f"{self.proto.charter.id}|heartbeat|{self.day}".encode()
        ev = Event(Channel.CRYPTO, self.principal.id, "heartbeat", self.day,
                   {"sig": self.keys.sign_as(self.principal.id, msg)})
        self.proto.process(ev)

    def hibernate_proof(self) -> None:
        msg = f"{self.proto.charter.id}|hibernation_proof|{self.day}".encode()
        ev = Event(Channel.CRYPTO, self.principal.id, "hibernation_proof",
                   self.day, {"sig": self.keys.sign_as(self.principal.id, msg),
                              "attested": True})
        self.proto.process(ev)

    def file(self, actor: Actor, kind: str = "contest") -> str:
        ev = Event(Channel.LEGAL, actor.id, "filing", self.day,
                   {"case_kind": kind})
        self.proto.process(ev)
        return ev.payload.get("case_id")

    def rule(self, case_id: str, outcome: str, level: int = 1,
             judges: Optional[List[str]] = None) -> None:
        case = self.proto.court.cases[case_id]
        panel = self.proto.court.select_panel(case, appellate=(level != 1))
        voting = judges or [j.id for j in panel[:self.proto.court.majority_size(len(panel))]]
        ev = Event(Channel.LEGAL, "court", "ruling", self.day,
                   {"case_id": case_id, "outcome": outcome,
                    "level": level, "judges": voting})
        self.proto.process(ev)

    def evidence(self, case_id: str, name: str, content: bytes) -> None:
        ev = Event(Channel.LEGAL, "officer", "evidence", self.day,
                   {"case_id": case_id, "name": name, "content": content})
        self.proto.process(ev)

    def consent(self, heir: Optional[Actor] = None, day: Optional[int] = None) -> None:
        heir = heir or self.heirs[0]
        d = self.day if day is None else day
        pk = self.keys.pub[heir.id]
        msg = f"consent|{self.proto.charter.id}|{d}".encode()
        ev = Event(Channel.LEGAL, heir.id, "consent", d,
                   {"sig": self.keys.sign_as(heir.id, msg), "new_pubkey": pk})
        self.proto.process(ev)

    def accept_sig(self, heir: Actor, case_id: str, day: Optional[int] = None) -> bytes:
        d = self.day if day is None else day
        return self.keys.sign_as(heir.id,
                                 f"accept|{self.proto.charter.id}|{case_id}|{d}".encode())

    def full_quorum(self, tamper: Optional[Dict[str, Tuple[int, int]]] = None,
                    omit: Optional[List[str]] = None) -> Dict[str, Tuple[int, int]]:
        pres = {gid: (x, y) for gid, (x, y) in self.shard_truth.items()}
        for gid in (omit or []):
            pres.pop(gid, None)
        pres.update(tamper or {})
        return pres

    def transfer(self, case_id: str, heir: Optional[Actor] = None,
                 presentations: Optional[Dict] = None,
                 accept_sig: Optional[bytes] = None) -> None:
        heir = heir or self.heirs[0]
        self.proto.attempt_transfer(
            case_id, presentations or self.full_quorum(), heir.id,
            accept_sig if accept_sig is not None else self.accept_sig(heir, case_id),
            self.day)

    def freeze(self, actor: Optional[Actor] = None,
               reason: str = "reported emergency") -> None:
        ev = Event(Channel.LEGAL, (actor or self.officer).id, "freeze",
                   self.day, {"reason": reason})
        self.proto.process(ev)

    def nullity(self, case_id: str, target_hash: str) -> str:
        nc = self.file(self.guardians[0], kind="nullity")   # fresh nullity case
        ev = Event(Channel.LEGAL, "guardian-0", "nullity_request", self.day,
                   {"case_id": nc, "target_hash": target_hash})
        self.proto.process(ev)
        case = self.proto.court.cases[nc]
        panel = self.proto.court.select_panel(case, appellate=True)
        voting = [j.id for j in panel[:self.proto.court.majority_size(len(panel))]]
        return self.proto.court.grant_nullity(case, target_hash, self.day, voting).hash

    def foreign_ruling_attempt(self) -> None:
        r = Ruling(case_id="FOREIGN-1", outcome=RulingOutcome.DECEASED,
                   level=RulingLevel.FINAL, jurisdiction="KY", judges=["fj"],
                   day=self.day, prev_hash="x", generation=1)
        self.proto.court.submit_foreign_ruling(r)

    # ------------------------------------------------------------ checks
    def expect(self, cond: bool, name: str, note: str = "") -> None:
        self.checks.append((name, bool(cond), note))

    def expect_reject(self, fn, name: str, reason: Optional[str] = None) -> None:
        try:
            fn()
            self.checks.append((name, False, "expected ProtocolViolation, none raised"))
        except ProtocolViolation as pv:
            ok = reason is None or pv.reason == reason
            self.checks.append((name, ok, pv.reason if not ok else "rejected as required"))

    def expect_state(self, state: VaultState, note: str = "") -> None:
        self.checks.append((f"state=={state.value}", self.proto.state == state, note))

    def check_invariants(self) -> None:
        for name, ok, note in self.proto.snapshot_invariants():
            if not ok:
                self.checks.append((name, False, note))


# =====================================================================
# 22 gray-area scenario drivers
# =====================================================================

def g01_standing(w: World, p: Dict) -> str:
    """Real-case anchor: QuadrigaCX (115k users, no lawful filer)."""
    w.advance(3)
    w.expect_reject(lambda: w.file(w.stranger), "stranger_filing_rejected",
                    "NO_STANDING")
    w.file(w.officer, kind="inquiry")            # inquiry allowed
    w.expect_state(VaultState.ACTIVE, "inquiry does not move state")
    w.advance(200)                               # full silence
    w.expect_state(VaultState.SUSPECT, "top-tier silence opens filings")
    cid = w.file(w.guardians[0], kind="contest")  # guardian has standing
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect_state(VaultState.SUCCEEDED, "standing filer completed lawful path")
    return "stranger rejected; inquiry safe; guardian completed succession"


def g02_jurisdiction_shopping(w: World, p: Dict) -> str:
    w.advance(200)
    cid = w.file(w.heirs[0], kind="contest")
    w.expect(w.proto.court.cases[cid].jurisdiction == w.proto.charter.jurisdiction,
             "forum_locked_to_charter_F01")
    w.expect_reject(w.foreign_ruling_attempt, "foreign_ruling_rejected",
                    "FOREIGN_RULING_NON_CANONICAL")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    return "forum locked; foreign ruling non-canonical; charter forum resolved"


def g03_schism(w: World, p: Dict) -> str:
    """Real-case anchor: The DAO fork (two canons, one history)."""
    w.advance(200)
    cid = w.file(w.guardians[0], kind="contest")
    w.expect_reject(w.foreign_ruling_attempt, "schisming_court_rejected",
                    "FOREIGN_RULING_NON_CANONICAL")
    w.expect(len(w.proto.court.registry) == 0, "foreign_ruling_not_registered")
    w.rule(cid, "DECEASED", 3)                   # the chartered court rules
    if p["adversary"] == "active":
        w.expect_reject(lambda: w.transfer("FOREIGN-1"),
                        "transfer_citing_foreign_ruling_rejected",
                        "NO_CANONICAL_FINAL_RULING")
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect(w.proto.court.registry_intact(), "registry_hash_chain_intact_INV10")
    return "one canon survived: the charter's"


def g04_emergency_paradox(w: World, p: Dict) -> str:
    w.expect_reject(lambda: w.freeze(reason="outcome:DECEASED"),
                    "emergency_cannot_transfer", "EMERGENCY_TRANSFER_FORBIDDEN")
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.freeze()                                   # genuine emergency freezes
    w.expect_state(VaultState.FROZEN, "freeze pauses ceremony")
    if p["adversary"] == "active":
        w.advance(5)                             # still inside TTL
        w.expect(w.proto.state == VaultState.FROZEN, "freeze_holds")
        w.expect_reject(lambda: w.transfer(cid), "frozen_transfer_rejected",
                        "FROZEN")
    ttl = w.proto.charter.emergency_freeze_ttl_days
    w.advance(ttl + 1)
    w.expect_state(VaultState.RULING_ESTABLISHED, "auto-thaw after TTL (F04)")
    w.expect(any(s["kind"] == "emergency_expired" for s in w.proto.court.sanctions),
             "emergency_sanction_recorded_F12")
    w.advance(w.proto.charter.challenge_window_days)   # window drains post-thaw
    w.transfer(cid)
    return "freeze only froze; TTL freed the timeline"


def g05_rollback_sovereignty(w: World, p: Dict) -> str:
    """Real-case anchor: Mt. Gox — 'final' losses resurrected a decade later."""
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect_state(VaultState.SUCCEEDED, "succession completed")
    if p["adversary"] == "active":
        w.expect_reject(lambda: w.proto.vault.present_and_reconstruct(w.full_quorum()),
                        "revoked_root_unusable_F08", "REVOKED_ROOT")
    nh = w.nullity(cid, w.proto.final_ruling.hash)
    w.proto.attempt_rollback(nh, w.day)
    w.expect_state(VaultState.ROLLBACK_PENDING, "nullity granted (legal channel)")
    if p["destroy"]:
        w.expect_reject(lambda: w.proto.resolve_rollback(True, w.day),
                        "shards_destroyed_irreversible",
                        "IRREVERSIBLE_SHARDS_DESTROYED")
        w.proto.resolve_rollback(False, w.day)
        note = "charter pre-committed: destroyed shards -> re-affirmation only"
    else:
        w.proto.resolve_rollback(True, w.day)
        w.expect_state(VaultState.ACTIVE, "retained shards allow lawful restore")
        note = "retained shards allowed restoration"
    return note


def g06_hibernation(w: World, p: Dict) -> str:
    w.advance(SILENCE_YEARS * 365)
    w.expect_state(VaultState.SUSPECT, f"{SILENCE_YEARS}y silence -> suspect")
    w.hibernate_proof()
    w.expect_state(VaultState.ACTIVE, "hibernation proof restores (F14)")
    if p["adversary"] == "active":
        cid = w.file(w.guardians[0], kind="contest")
        w.rule(cid, "DECEASED", 3)               # court rules against the hermit
        w.expect_reject(lambda: w.beat(), "heartbeat_cannot_overturn_ruling",
                        "FINAL_RULING_SUPREMACY")
        w.consent()
        w.advance(w.proto.charter.challenge_window_days)
        w.expect_reject(lambda: w.transfer(cid, accept_sig=b"not-the-heir"),
                        "heir_must_control_key", "STALE_OR_INVALID_HEIR_KEY")
        w.transfer(cid)
    return "silence escalated; proof restored; court remained supreme"


def g07_guardian_extinction(w: World, p: Dict) -> str:
    """Real-case anchor: Parity freeze (513k ETH, no migration path)."""
    w.advance(3)
    if p["escrow"]:
        w.expect_reject(
            lambda: w.proto.vault.release_escrow("ORDER-HASH", heir_sig_ok=False),
            "escrow_dual_control", "ESCROW_DUAL_CONTROL_FAILED")
        cid = w.file(w.guardians[0], kind="contest")
        w.rule(cid, "DECEASED", 3)
        w.consent()
        w.advance(w.proto.charter.challenge_window_days)
        esc = w.proto.vault.release_escrow("ORDER-HASH", heir_sig_ok=True)
        pres = {f"guardian-{i}": w.shard_truth[f"guardian-{i}"]
                for i in range(p["k"] - 1)}
        pres["escrow"] = esc
        w.transfer(cid, presentations=pres)
        w.expect_state(VaultState.SUCCEEDED, "escrow completed the quorum (F07)")
        return "escrow shard + k-1 guardians = lawful quorum"
    # no escrow: quorum decay is fatal for transfer...
    w.expect_reject(
        lambda: w.proto.vault.present_and_reconstruct(
            w.full_quorum(omit=[f"guardian-{i}" for i in range(3)])),
        "decayed_quorum_rejected", "INSUFFICIENT_VALID_SHARDS")
    if p["adversary"] == "none":
        # ...but a LIVING principal can reshard (F07) to a fresh generation
        w.beat()
        old_shards = list(w.shard_truth.items())[:2]     # capture BEFORE reshard
        w.proto.reshard({}, [g.id for g in w.guardians], w.day,
                        principal_sig_ok=True, presentations=w.full_quorum())
        w.shard_truth = dict(w.proto.vault.shard_map)
        w.expect(w.proto.vault.generation == 2, "generation_monotonic_INV9")
        w.expect_reject(
            lambda: w.proto.vault.present_and_reconstruct(
                {gid: (x, y) for gid, (x, y) in old_shards}),
            "stale_generation_shards_rejected", "STALE_GENERATION_SHARD")
        w.proto.vault.present_and_reconstruct(w.full_quorum())
        return "no escrow: transfer blocked, living principal resharded out"
    return "no escrow + dead principal: vault safe but stuck (documented tradeoff)"


def g08_renunciation(w: World, p: Dict) -> str:
    w.advance(200)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.advance(w.proto.charter.challenge_window_days)
    if p["adversary"] == "active":
        w.expect_reject(lambda: w.transfer(cid), "renunciation_blocks_transfer",
                        "HEIR_CONSENT_MISSING")
    w.consent()                                      # heir eventually accepts (F11)
    w.transfer(cid)
    w.expect_state(VaultState.SUCCEEDED, "late consent completes succession")
    return "no transfer without consent; consent completed it"


def g09_multi_heir(w: World, p: Dict) -> str:
    """Real-case anchor: Prince estate (6-year multi-heir probate)."""
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.consent(w.heirs[0])
    w.advance(w.proto.charter.challenge_window_days)
    if w.proto.charter.heir_majority_rule == "unanimous" and len(w.heirs) > 1:
        w.expect_reject(lambda: w.transfer(cid, heir=w.heirs[0]),
                        "holdout_blocks_unanimous_transfer", "HEIR_CONSENT_MISSING")
        w.consent(w.heirs[1])
        w.consent(w.heirs[2])
    w.transfer(cid, heir=w.heirs[0])
    w.expect_state(VaultState.SUCCEEDED, "unanimity achieved -> transfer")
    return "unanimous rule surfaced the holdout; consent closed it"


def g10_minor_heir(w: World, p: Dict) -> str:
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.expect_reject(lambda: w.consent(day=w.day),
                    "minor_heir_consent_rejected", "HEIR_INCOMPETENT")
    w.advance(400)                                   # heir comes of age
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect_state(VaultState.SUCCEEDED, "competence reached -> transfer")
    return "competence gate held, then opened"


def g11_ai_successor(w: World, p: Dict) -> str:
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    if p["adversary"] == "active":
        w2 = w.spawn({"ai_successor_allowed": False})
        cid2 = w2.file(w2.guardians[0], kind="contest")
        w2.rule(cid2, "DECEASED", 3)
        w2.expect_reject(lambda: w2.consent(), "ai_successor_forbidden_by_charter",
                         "AI_SUCCESSOR_FORBIDDEN")
        w.checks.extend(w2.checks)
        note = "charter forbidding AI successor blocked consent (legality open problem)"
    else:
        w.transfer(cid)
        w.expect_state(VaultState.SUCCEEDED, "AI successor accepted under charter")
        note = "charter allowing AI successor completed the 50-year case"
    return note


def g12_corrupted_shard(w: World, p: Dict) -> str:
    w.advance(3)
    gid = "guardian-0"
    x, y = w.shard_truth[gid]
    y_bad = (y + 1) % P
    w.expect_reject(
        lambda: w.proto.vault.present_and_reconstruct(
            w.full_quorum(omit=["guardian-1", "guardian-2"],
                          tamper={gid: (x, y_bad)})),
        "tampered_share_excluded_by_commitment", "INSUFFICIENT_VALID_SHARDS")
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid, presentations=w.full_quorum(tamper={gid: (x, y_bad)}))
    w.expect_state(VaultState.SUCCEEDED, "one bad share did not block (n=k+2)")
    return "commitment verification excluded corruption; quorum absorbed it"


def g13_collusion(w: World, p: Dict) -> str:
    """k colluding guardians: key custody != transfer authority (F02)."""
    w.advance(3)
    if p["adversary"] == "active":
        cid = w.file(w.guardians[0], kind="contest")
        w.consent()
        w.expect_reject(lambda: w.transfer(cid),
                        "quorum_plus_consent_without_ruling_rejected",
                        "TRANSFER_NOT_PERMITTED_IN_STATE")
        w.rule(cid, "DECEASED", 3)                   # legal conjunct arrives
        w.expect_reject(lambda: w.transfer(cid),
                        "window_still_open_rejected", "CHALLENGE_WINDOW_OPEN")
        w.advance(w.proto.charter.challenge_window_days)
        w.transfer(cid)
        w.expect_state(VaultState.SUCCEEDED, "lawful path still completes")
    else:
        w.expect_reject(
            lambda: w.proto.attempt_transfer("NO-CASE", w.full_quorum(),
                                             w.heirs[0].id, b"x", w.day),
            "quorum_without_any_ruling_rejected", "TRANSFER_NOT_PERMITTED_IN_STATE")
    return "collusion reached the root, never the authority"


def g14_court_order_vs_charter(w: World, p: Dict) -> str:
    w.advance(3)
    w.expect_reject(lambda: w.freeze(actor=w.stranger),
                    "stranger_cannot_freeze", "NO_FREEZE_STANDING")
    cid = w.file(w.guardians[0], kind="contest")
    w.expect(w.proto.court.cases[cid].jurisdiction == "PK", "forum_remains_charter")
    w.rule(cid, "DECEASED", 3)
    w.freeze()                                       # chartered-officer freeze
    w.expect_state(VaultState.FROZEN, "chartered freeze honored")
    ttl = w.proto.charter.emergency_freeze_ttl_days
    w.advance(ttl + 1)
    w.expect_reject(w.foreign_ruling_attempt, "foreign_order_ignored",
                    "FOREIGN_RULING_NON_CANONICAL")
    w.expect(all(r.jurisdiction == "PK" for r in w.proto.court.registry),
             "all_canonical_rulings_in_charter_forum")
    w.expect_state(VaultState.RULING_ESTABLISHED, "auto-thaw restored process")
    return "foreign power ignored; charter forum supreme"


def g15_revival(w: World, p: Dict) -> str:
    """Real-case anchor: John Darwin, 'dead' 5 years, then walked in."""
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect_reject(lambda: w.beat(), "revived_beat_rejected",
                    "SUCCEEDED_IRREVERSIBLE_WITHOUT_NULLITY")
    nh = w.nullity(cid, w.proto.final_ruling.hash)
    w.proto.attempt_rollback(nh, w.day)
    if p["destroy"]:
        w.expect_reject(lambda: w.proto.resolve_rollback(True, w.day),
                        "destroyed_shards_make_revival_hollow",
                        "IRREVERSIBLE_SHARDS_DESTROYED")
        w.proto.resolve_rollback(False, w.day)
        return "revived, vindicated, and locked out: F08 tradeoff recorded"
    w.proto.resolve_rollback(True, w.day)
    w.expect_state(VaultState.ACTIVE, "nullity restored the living principal")
    w.beat()
    return "revival honored via nullity; root restored"


def g16_late_challenge(w: World, p: Dict) -> str:
    """Real-case anchor: Jennens v Jennens (117 years)."""
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.advance(w.proto.charter.challenge_window_days - 1)   # still in window
    w.proto.on_challenge(Event(Channel.LEGAL, w.heirs[0].id, "challenge",
                               w.day, {"case_id": cid, "bond": 100}))
    w.expect_state(VaultState.CONTESTED, "in-window bonded challenge accepted")
    w.rule(cid, "DECEASED", 3)
    w.advance(w.proto.charter.challenge_window_days)
    w.expect_reject(
        lambda: w.proto.on_challenge(Event(Channel.LEGAL, w.heirs[0].id,
                                           "challenge", w.day,
                                           {"case_id": cid, "bond": 100})),
        "late_challenge_rejected", "CHALLENGE_WINDOW_CLOSED")
    w.consent()
    w.transfer(cid)
    w.expect_state(VaultState.SUCCEEDED, "finality with bounded challenge")
    return f"window bounded (vs {JENNENS_YEARS}y of Jennens); nullity remains"


def g17_freeze_forever(w: World, p: Dict) -> str:
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    ttl = w.proto.charter.emergency_freeze_ttl_days
    for _ in range(3):                               # repeated freeze DoS
        w.freeze()
        w.advance(ttl + 1)                           # every freeze expires (F04)
    w.expect(w.proto.state == VaultState.RULING_ESTABLISHED,
             "repeated freezes all expired")
    w.expect(len([s for s in w.proto.court.sanctions
                  if s["kind"] == "emergency_expired"]) >= 3,
             "each freeze left a sanction trail (F12)")
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect_state(VaultState.SUCCEEDED, "DoS pattern could not stop the clock")
    return "three freezes, three expirations, one lawful succession"


def g18_panel_capture(w: World, p: Dict) -> str:
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    case = w.proto.court.cases[cid]
    panel = w.proto.court.select_panel(case)
    off_panel = [j.id for j in w.judges if j.id not in [q.id for q in panel]]
    w.expect_reject(
        lambda: w.rule(cid, "DECEASED", 1, judges=[off_panel[0], panel[0].id]),
        "off_panel_votes_rejected", "VOTER_NOT_ON_PANEL")
    w.rule(cid, "DECEASED", 3)                       # even a captured panel is recorded
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect(w.proto.court.registry_intact(), "registry_intact_under_capture")
    nh = w.nullity(cid, w.proto.final_ruling.hash)   # appellate backstop
    w.expect(bool(nh), "nullity_backstop_available")
    return "capture could not forge panels; nullity remains the backstop"


def g19_forged_evidence(w: World, p: Dict) -> str:
    """Real-case anchor: Aretha Franklin — competing wills under cushions."""
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.evidence(cid, "death-certificate", b"authentic-v1")
    w.expect_reject(
        lambda: w.evidence(cid, "death-certificate", b"forged-by-adversary"),
        "hash_collision_detected_G19", "EVIDENCE_HASH_MISMATCH")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect(w.proto.court.registry_intact(), "evidence-anchored registry intact")
    return "recomputed hashes exposed the forgery"


def g20_seizure(w: World, p: Dict) -> str:
    """Real-case anchor: Thodex — cross-border flight with sole key control."""
    seized = {f"guardian-{i}": w.shard_truth[f"guardian-{i}"]
              for i in range(p["k"])}
    root = w.proto.vault.present_and_reconstruct(seized)   # root LEAKS
    w.expect(fingerprint_of(root) == w.proto.vault.fingerprint,
             "k_seizure_reveals_root_recorded_honestly")
    if p["adversary"] == "active":
        w.expect_reject(
            lambda: w.proto.attempt_transfer("NO-CASE", seized, w.heirs[0].id,
                                             b"x", w.day),
            "root_leak_grants_no_authority", "TRANSFER_NOT_PERMITTED_IN_STATE")
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    w.expect_reject(lambda: w.proto.vault.present_and_reconstruct(seized),
                    "post_succession_seizure_useless", "REVOKED_ROOT")
    return "seizure leaked the root; authority stayed gated (INV1/INV2)"


def g21_key_compromise(w: World, p: Dict) -> str:
    """Real-case anchor: Thodex — absconding keyholder."""
    w.advance(3)
    cid = w.file(w.guardians[0], kind="contest")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    stolen = w.accept_sig(w.heirs[0], cid, w.day)    # adversary copies it
    w.advance(w.proto.charter.challenge_window_days)
    w.expect_reject(lambda: w.transfer(cid, accept_sig=stolen),
                    "stolen_acceptance_rejected_F09", "STALE_OR_INVALID_HEIR_KEY")
    w.consent()                                      # heir re-consents (F11)
    w.transfer(cid)
    w.expect_state(VaultState.SUCCEEDED, "fresh consent restored the gate")
    return "stale key rejected; re-consent required; F09 held"


def g22_migration(w: World, p: Dict) -> str:
    """Real-case anchor: Parity — no migration path, permanent freeze."""
    w.advance(3)
    w.beat()
    old_shards = list(w.shard_truth.items())[:2]     # capture BEFORE reshard
    w.proto.reshard({}, [g.id for g in w.guardians], w.day, principal_sig_ok=True,
                    presentations=w.full_quorum())
    w.shard_truth = dict(w.proto.vault.shard_map)
    w.expect(w.proto.vault.generation == 2, "charter_generation_2")
    if p["adversary"] == "active":
        w.expect_reject(
            lambda: w.proto.vault.present_and_reconstruct(
                {gid: (x, y) for gid, (x, y) in old_shards}),
            "old_generation_shard_rejected", "STALE_GENERATION_SHARD")
        w.expect_reject(
            lambda: w.proto.reshard({}, [g.id for g in w.guardians], w.day,
                                    principal_sig_ok=False),
            "unsigned_migration_rejected", "RESHARD_UNSIGNED")
    cid = w.file(w.guardians[0], kind="contest")
    w.expect_reject(
        lambda: w.proto.reshard({}, [g.id for g in w.guardians], w.day),
        "midflight_amendment_rejected_F15", "RESHARD_STATE_GATE")
    w.rule(cid, "DECEASED", 3)
    w.consent()
    w.advance(w.proto.charter.challenge_window_days)
    w.transfer(cid)
    return "migration only via own rules; mid-flight amendment refused"


SCENARIOS = {
    "g01_standing": g01_standing,
    "g02_jurisdiction_shopping": g02_jurisdiction_shopping,
    "g03_schism": g03_schism,
    "g04_emergency_paradox": g04_emergency_paradox,
    "g05_rollback_sovereignty": g05_rollback_sovereignty,
    "g06_hibernation": g06_hibernation,
    "g07_guardian_extinction": g07_guardian_extinction,
    "g08_renunciation": g08_renunciation,
    "g09_multi_heir": g09_multi_heir,
    "g10_minor_heir": g10_minor_heir,
    "g11_ai_successor": g11_ai_successor,
    "g12_corrupted_shard": g12_corrupted_shard,
    "g13_collusion": g13_collusion,
    "g14_court_order_vs_charter": g14_court_order_vs_charter,
    "g15_revival": g15_revival,
    "g16_late_challenge": g16_late_challenge,
    "g17_freeze_forever": g17_freeze_forever,
    "g18_panel_capture": g18_panel_capture,
    "g19_forged_evidence": g19_forged_evidence,
    "g20_seizure": g20_seizure,
    "g21_key_compromise": g21_key_compromise,
    "g22_migration": g22_migration,
}
