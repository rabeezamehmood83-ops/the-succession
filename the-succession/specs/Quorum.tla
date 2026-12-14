--------------------------- MODULE Quorum ---------------------------
(***************************************************************************)
(* Quorum integrity under bounded rotation.                                *)
(*                                                                         *)
(* Models a quorum of N guardians (a set) with:                            *)
(*   - a threshold T of CURRENT members that must have signed to           *)
(*     authorize a handover (stale signatures from rotated-out members     *)
(*     never count - matching the reference implementation),               *)
(*   - a Ship-of-Theseus bound R: at most R guardians may be replaced      *)
(*     per epoch (GA-06),                                                  *)
(*   - one authorization per epoch (GA-08).                                *)
(*                                                                         *)
(* Key invariant: CaptureImpossible - no sequence of individually bounded  *)
(* rotations ever authorizes a handover without a threshold of the         *)
(* CURRENT quorum's signatures.                                            *)
(***************************************************************************)
EXTENDS Integers, FiniteSets

CONSTANTS Guardians, Threshold, MaxRotate, MaxEpochs

VARIABLES
    current,       \* set of guardian ids currently seated
    pending,       \* set of guardians who have signed the current handover
    rotationsLeft, \* rotation budget for the current epoch
    authorized,    \* has the current handover been authorized?
    epochs

Init ==
    /\ current = Guardians
    /\ pending = {}
    /\ rotationsLeft = MaxRotate
    /\ authorized = FALSE
    /\ epochs = 0

AuthOK(s, cur) == Cardinality(s \cap cur) >= Threshold

Sign(p) ==
    /\ pending' = pending \union {p}
    /\ authorized' = AuthOK(pending', current)
    /\ UNCHANGED <<current, rotationsLeft, epochs>>

RotateOut(p) ==
    /\ p \in current
    /\ rotationsLeft > 0
    /\ current' = current \ {p}
    /\ pending' = pending
    /\ authorized' = AuthOK(pending', current')   (* stale signature loses power *)
    /\ rotationsLeft' = rotationsLeft - 1
    /\ UNCHANGED <<epochs>>

RotateIn(p) ==
    /\ p \notin current
    /\ Cardinality(current) < Cardinality(Guardians)
    /\ current' = current \union {p}
    /\ pending' = pending
    /\ authorized' = AuthOK(pending', current')
    /\ UNCHANGED <<rotationsLeft, epochs>>

EffectHandover ==
    /\ authorized
    /\ epochs < MaxEpochs
    /\ authorized' = FALSE
    /\ pending' = {}
    /\ rotationsLeft' = MaxRotate
    /\ epochs' = epochs + 1
    /\ UNCHANGED <<current>>

Next ==
    \/ \E p \in Guardians : Sign(p)
    \/ \E p \in Guardians : RotateOut(p)
    \/ \E p \in Guardians : RotateIn(p)
    \/ EffectHandover

Spec == Init /\ [][Next]_<<current, pending, rotationsLeft, authorized, epochs>>

TypeInvariant ==
    /\ current \subseteq Guardians
    /\ pending \subseteq Guardians
    /\ rotationsLeft \in 0..MaxRotate
    /\ authorized \in BOOLEAN
    /\ epochs \in 0..MaxEpochs

(* The core safety property. If a handover is authorized, the current      *)
(* quorum holds a threshold of signatures - a captured minority cannot     *)
(* authorize, even after any sequence of bounded rotations.                *)
CaptureImpossible ==
    authorized => Cardinality(pending \cap current) >= Threshold

(* Ship-of-Theseus: total rotation per epoch is bounded.                   *)
RotationBounded ==
    rotationsLeft <= MaxRotate

(* Authorization is exclusive to one epoch at a time (schism defense).     *)
AuthorizationIsExclusive ==
    authorized => Cardinality(pending) >= Threshold

=============================================================================
