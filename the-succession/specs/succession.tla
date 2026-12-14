MODULE succession
(***************************************************************************)
(* The Succession — TLA+ model,  draft.                                *)
(*                                                                         *)
(* Doctrine under verification: "liveness is cryptographic, life is legal" *)
(*   - Beat / PresentQuorum are the CRYPTO channel: they can never set a   *)
(*     legal fact (ruling, consent, nullity) and never clear a final one.  *)
(*   - Rule / Nullity / Consent are the LEGAL channel: they can never      *)
(*     touch liveness timers.                                             *)
(*   - Transfer (succession) requires the CONJUNCTION: final terminal      *)
(*     ruling (legal) + quorum presented (crypto) + drained challenge      *)
(*     window + consent. This is the Life-Gap invariant INV1.              *)
(*   - The only lawful post-succession movement is a nullity (INV2).       *)
(*                                                                         *)
(* TLC config (succession.cfg):                                            *)
(*   CONSTANTS  Quorum = 2, Timeout = 3, WindowLen = 2, FreezeTTL = 3,     *)
(*              DestroyOnSuccession = FALSE                                *)
(*   INVARIANTS TypeOK, LifeGap, NoSilentRollback, FreezeBounded,          *)
(*              NoRevivalByHeartbeat                                       *)
(*   PROPERTIES  SuccessionLiveness, FreezeIsTemporary                     *)
(*   Check the DestroyOnSuccession = TRUE variant as a second run: the     *)
(*   spec stays correct, but Restore becomes disabled (one-way door).      *)
(***************************************************************************)
EXTENDS Naturals

CONSTANTS Quorum,            (* k: shards required for reconstruction       *)
          Timeout,           (* silence days before SUSPECT                 *)
          WindowLen,         (* challenge window (days)                     *)
          FreezeTTL,         (* emergency freeze TTL (days)                 *)
          DestroyOnSuccession(* charter pre-commitment (F08 strictness)     *)

ASSUME QuorumAssume == Quorum >= 1
ASSUME WindowAssume == WindowLen >= 0
ASSUME FreezeAssume == FreezeTTL >= 1

VARIABLES
  \* clock & liveness (crypto channel state)
  clock,            (* day counter                       *)
  lastBeat,         (* day of last signed heartbeat      *)
  \* legal channel state
  state,            (* vault state                       *)
  finalRuling,      (* "none" | "dead" | "incap" | "alive" *)
  window,           (* remaining challenge-window days   *)
  consented,        (* heir co-signed acceptance (F11)   *)
  \* crypto channel state
  quorumPresented,  (* >= k verified shards at ceremony  *)
  \* cross-cutting
  revoked,          (* F08 revocation after succession   *)
  frozenPrev,       (* state to restore after freeze     *)
  freezeUntil,      (* freeze expiry                     *)
  destroyed,        (* shards destroyed at succession    *)
  nullity           (* a nullity ruling exists           *)

vars == << state, clock, lastBeat, window, finalRuling, consented,
           quorumPresented, revoked, frozenPrev, freezeUntil,
           destroyed, nullity >>

States == {"active", "suspect", "contested", "ruling_est",
           "transferring", "succeeded", "frozen", "rollback_pending"}

Init ==
  /\ state = "active"
  /\ clock = 0
  /\ lastBeat = 0
  /\ window = 0
  /\ finalRuling = "none"
  /\ consented = FALSE
  /\ quorumPresented = FALSE
  /\ revoked = FALSE
  /\ frozenPrev = "none"
  /\ freezeUntil = 0
  /\ destroyed = FALSE
  /\ nullity = FALSE

(* ---------------------------------------------------------------------- *)
(* CRYPTO CHANNEL — can never write a legal fact (INV5)                    *)
(* ---------------------------------------------------------------------- *)

Beat ==                                    (* signed heartbeat: F10/F14   *)
  /\ state \in {"active", "suspect"}
  /\ finalRuling \notin {"dead", "incap"}  (* legal supremacy             *)
  /\ lastBeat' = clock
  /\ state' = "active"
  /\ UNCHANGED << clock, window, finalRuling, consented, quorumPresented,
                   revoked, frozenPrev, freezeUntil, destroyed, nullity >>

PresentQuorum ==                           (* k verified shards staged    *)
  /\ quorumPresented' = TRUE
  /\ UNCHANGED << state, clock, lastBeat, window, finalRuling, consented,
                   revoked, frozenPrev, freezeUntil, destroyed, nullity >>

Silence ==                                 (* a day passes                *)
  /\ clock' = clock + 1
  /\ state' = IF state = "active" /\ clock' - lastBeat > Timeout
              THEN "suspect" ELSE state
  /\ window' = IF state = "ruling_est" /\ window > 0 THEN window - 1
               ELSE window
  /\ UNCHANGED << lastBeat, finalRuling, consented, quorumPresented,
                   revoked, frozenPrev, freezeUntil, destroyed, nullity >>

(* ---------------------------------------------------------------------- *)
(* LEGAL CHANNEL — can never touch liveness timers (INV5)                  *)
(* ---------------------------------------------------------------------- *)

File ==
  /\ state \in {"active", "suspect"}
  /\ state' = "contested"
  /\ UNCHANGED << clock, lastBeat, window, finalRuling, consented,
                   quorumPresented, revoked, frozenPrev, freezeUntil,
                   destroyed, nullity >>

Rule ==                                    (* the court decides LIFE      *)
  /\ state = "contested"
  /\ finalRuling' \in {"dead", "incap", "alive"}
  /\ window' = IF finalRuling' \in {"dead", "incap"} THEN WindowLen ELSE 0
  /\ state' = IF finalRuling' \in {"dead", "incap"} THEN "ruling_est"
              ELSE "active"
  /\ UNCHANGED << clock, lastBeat, consented, quorumPresented, revoked,
                   frozenPrev, freezeUntil, destroyed, nullity >>

Consent ==                                 (* F11 dual-key inauguration   *)
  /\ consented' = TRUE
  /\ UNCHANGED << state, clock, lastBeat, window, finalRuling,
                   quorumPresented, revoked, frozenPrev, freezeUntil,
                   destroyed, nullity >>

Challenge ==                               (* F03 bonded challenge        *)
  /\ state = "ruling_est"
  /\ window > 0
  /\ state' = "contested"
  /\ window' = 0
  /\ finalRuling' = "none"
  /\ UNCHANGED << clock, lastBeat, consented, quorumPresented, revoked,
                   frozenPrev, freezeUntil, destroyed, nullity >>

Freeze ==                                  (* F04 time-boxed, no outcome  *)
  /\ state \in {"active", "suspect", "contested", "ruling_est"}
  /\ frozenPrev' = state
  /\ freezeUntil' = clock + FreezeTTL
  /\ state' = "frozen"
  /\ UNCHANGED << clock, lastBeat, window, finalRuling, consented,
                   quorumPresented, revoked, destroyed, nullity >>

Thaw ==                                    (* freeze cannot outlive TTL   *)
  /\ state = "frozen"
  /\ clock >= freezeUntil
  /\ state' = frozenPrev
  /\ frozenPrev' = "none"
  /\ UNCHANGED << clock, lastBeat, window, finalRuling, consented,
                   quorumPresented, revoked, freezeUntil, destroyed, nullity >>

(* ---------------------------------------------------------------------- *)
(* The ceremony — the only path to "succeeded" (INV1 conjunction)          *)
(* ---------------------------------------------------------------------- *)

Transfer ==
  /\ state = "ruling_est"
  /\ window = 0
  /\ finalRuling \in {"dead", "incap"}
  /\ consented
  /\ quorumPresented                       (* the crypto conjunct         *)
  /\ state' = "succeeded"
  /\ revoked' = TRUE                       (* F08                         *)
  /\ destroyed' = DestroyOnSuccession
  /\ UNCHANGED << clock, lastBeat, window, finalRuling, consented,
                   quorumPresented, frozenPrev, freezeUntil, nullity >>

(* ---------------------------------------------------------------------- *)
(* Post-succession: only a court can move a succeeded vault (INV2)         *)
(* ---------------------------------------------------------------------- *)

Nullity ==
  /\ state = "succeeded"
  /\ nullity' = TRUE
  /\ state' = "rollback_pending"
  /\ UNCHANGED << clock, lastBeat, window, finalRuling, consented,
                   quorumPresented, revoked, frozenPrev, freezeUntil,
                   destroyed >>

Restore ==                                 (* nullity restores principal  *)
  /\ state = "rollback_pending"
  /\ ~destroyed                            (* one-way door if shards gone *)
  /\ state' = "active"
  /\ revoked' = FALSE
  /\ finalRuling' = "none"
  /\ window' = 0
  /\ UNCHANGED << clock, lastBeat, consented, quorumPresented, frozenPrev,
                   freezeUntil, destroyed, nullity >>

ReAffirm ==
  /\ state = "rollback_pending"
  /\ state' = "succeeded"
  /\ UNCHANGED << clock, lastBeat, window, finalRuling, consented,
                   quorumPresented, revoked, frozenPrev, freezeUntil,
                   destroyed, nullity >>

Next ==
  \/ Beat        \/ PresentQuorum \/ Silence
  \/ File        \/ Rule          \/ Consent  \/ Challenge
  \/ Freeze      \/ Thaw
  \/ Transfer    \/ Nullity       \/ Restore  \/ ReAffirm

(* ---------------------------------------------------------------------- *)
(* Invariants                                                              *)
(* ---------------------------------------------------------------------- *)

TypeOK ==
  /\ state \in States
  /\ clock \in Nat /\ lastBeat \in Nat /\ window \in Nat
  /\ freezeUntil \in Nat
  /\ finalRuling \in {"none", "dead", "incap", "alive"}
  /\ frozenPrev \in States \cup {"none"}
  /\ consented \in BOOLEAN /\ quorumPresented \in BOOLEAN
  /\ revoked \in BOOLEAN /\ destroyed \in BOOLEAN /\ nullity \in BOOLEAN

(* THE Life-Gap: succession requires the legal+crypto conjunction. *)
LifeGap ==
  state = "succeeded" =>
    /\ finalRuling \in {"dead", "incap"}   (* legal conjunct   *)
    /\ consented                            (* F11              *)
    /\ quorumPresented                      (* crypto conjunct  *)
    /\ window = 0                           (* F03 window spent *)
    /\ revoked                              (* F08              *)

NoSilentRollback == state = "succeeded" => revoked

FreezeBounded == state = "frozen" => freezeUntil - clock <= FreezeTTL

NoRevivalByHeartbeat ==
  finalRuling \in {"dead", "incap"} => state # "active"

(* ---------------------------------------------------------------------- *)
(* Liveness (under fairness): succession completes; freezes are temporary. *)
(* ---------------------------------------------------------------------- *)

FairSilence   == WF_vars(Silence)
FairConsent   == WF_vars(Consent)
FairQuorum    == WF_vars(PresentQuorum)
FairThaw      == WF_vars(Thaw)

SuccessionLiveness ==
  (finalRuling = "dead" /\ consented /\ quorumPresented) ~> state = "succeeded"

FreezeIsTemporary == state = "frozen" ~> state # "frozen"

Spec ==
  /\ Init
  /\ [][Next]_vars
  /\ FairSilence
  /\ FairConsent
  /\ FairQuorum
  /\ FairThaw

=============================================================================
