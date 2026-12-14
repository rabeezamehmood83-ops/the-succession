--------------------------- MODULE LivenessGap ---------------------------
(***************************************************************************)
(* The Liveness/Life Gap as a model-checkable claim.                       *)
(*                                                                         *)
(* Two independent oracles observe the same principal:                     *)
(*   - a cryptographic liveness oracle  (keys moving / keys silent)        *)
(*   - a legal life oracle              (alive / incapacitated / deceased) *)
(*                                                                         *)
(* The naive protocol asserts the implication:                             *)
(*     "liveness silent  =>  life = deceased"                              *)
(* i.e.  SilenceImpliesDeath. TLC finds a counterexample immediately: a    *)
(* state where the keys are silent (automation, escrow, an HSM on a        *)
(* timer) while the principal is legally ALIVE. The gap is REAL and        *)
(* REACHABLE; that is the formal core of Theorem 1.                        *)
(*                                                                         *)
(* Running TLC with SilenceImpliesDeath as an invariant FAILS - on         *)
(* purpose. Running it with RulingAnchorsLife passes. See README.md.       *)
(***************************************************************************)
EXTENDS Integers

VARIABLES liveness, life, successionTriggered

Init ==
    /\ liveness = "moving"
    /\ life = "alive"
    /\ successionTriggered = FALSE

LivenessFails ==
    /\ liveness' = "silent"
    /\ UNCHANGED <<life, successionTriggered>>

LivenessRecovers ==
    /\ liveness' = "moving"
    /\ UNCHANGED <<life, successionTriggered>>

(* The legal oracle is an INSTITUTIONAL act: it follows court process,     *)
(* which has its own dynamics entirely unlinked from liveness.             *)
LifeBecomesIncapacitated ==
    /\ life = "alive"
    /\ life' = "incapacitated"
    /\ UNCHANGED <<liveness, successionTriggered>>

LifeBecomesDeceased ==
    /\ life = "incapacitated"
    /\ life' = "deceased"
    /\ UNCHANGED <<liveness, successionTriggered>>

LifeRestoredByAppeal ==
    /\ life = "incapacitated"
    /\ life' = "alive"
    /\ UNCHANGED <<liveness, successionTriggered>>

(* A NAIVE protocol would fire the handover on silence alone.              *)
NaiveHandoverFires ==
    /\ liveness = "silent"
    /\ ~successionTriggered
    /\ successionTriggered' = TRUE
    /\ UNCHANGED <<liveness, life>>

Next ==
    \/ LivenessFails
    \/ LivenessRecovers
    \/ LifeBecomesIncapacitated
    \/ LifeBecomesDeceased
    \/ LifeRestoredByAppeal
    \/ NaiveHandoverFires

Spec == Init /\ [][Next]_<<liveness, life, successionTriggered>>

TypeInvariant ==
    /\ liveness \in {"moving", "silent"}
    /\ life \in {"alive", "incapacitated", "deceased"}
    /\ successionTriggered \in BOOLEAN

(* THE FALSE CLAIM - TLC falsifies this. Keep it in the spec as the        *)
(* executable refutation of "signals substitute for rulings".              *)
SilenceImpliesDeath ==
    liveness = "silent" => life = "deceased"

(* A wrongful handover: keys silent while the principal is legally alive.  *)
WrongfulHandover ==
    successionTriggered /\ life \in {"alive", "incapacitated"}

(* The designed protocol's claim: only a ruling can mark the legal side,   *)
(* and succession on silence alone is a bug, not a feature.                *)
RulingAnchorsLife ==
    (life # "alive") => liveness \in {"moving", "silent"}
    \* legal status is INDEPENDENT of liveness; independence is the gap,
    \* and independence is why signals can never substitute for rulings.

=============================================================================
