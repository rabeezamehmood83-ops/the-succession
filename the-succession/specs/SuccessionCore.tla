---- MODULE SuccessionCore ----

EXTENDS Integers, FiniteSets, TLC

(***************************************************************************)
(* The Succession - Track B formal draft.                          *)
(*                                                                         *)
(* Models the protocol core of docs/PROTOCOL.md section 4:                 *)
(*   - silence is a signal (Initiate), never a verdict                     *)
(*   - settlement requires the Legal Certification Event (Certify: cert)   *)
(*     - there is NO edge from silence to settlement                       *)
(*   - compromised guardians (AKeys) can sign but cannot forge an LCE      *)
(*   - settlement inside the finality window can be clawed back            *)
(*                                                                         *)
(* Checked by TLC (free, local):                                           *)
(*   java -cp tla2tools.jar tla2tools.TLC succession.cfg                   *)
(* Mirrored by an independent exhaustive Python checker (model_check.py).  *)
(***************************************************************************)

CONSTANTS
  Guardians,   \* set of guardian identities
  Quorum,      \* k
  Delay,       \* D: silence ticks before initiation is lawful (abstract)
  Contest,     \* W: contest window in ticks
  Finality,    \* F: clawback window after settlement
  AKeys,       \* guardian keys held by the adversary
  MaxTick      \* model-checking bound on the abstract clock

VARIABLES
  tick,        \* abstract clock
  lastBeat,    \* tick of the last sovereign heartbeat
  phase,       \* active | initiated | contested | certified | settled
  sigs,        \* guardians whose signatures are on file
  cert,        \* Legal Certification Event present (the Life-Gap Gate)
  settledTick  \* tick of settlement (-1 = never)

Vars == <<tick, lastBeat, phase, sigs, cert, settledTick>>

IsSilent == tick - lastBeat >= Delay

QuorumReached == Cardinality(sigs) >= Quorum

Init ==
  /\ tick = 0
  /\ lastBeat = 0
  /\ phase = "active"
  /\ sigs = {}
  /\ cert = FALSE
  /\ settledTick = -1

(* Sovereign liveness signal; returning from a pre-settlement phase resets *)
Heartbeat ==
  /\ phase \in {"active", "initiated", "contested"}
  /\ lastBeat' = tick
  /\ sigs' = {}
  /\ cert' = FALSE
  /\ phase' = "active"
  /\ UNCHANGED <<tick, settledTick>>

(* Abstract clock advance (bounded for model checking) *)
Tick ==
  /\ tick < MaxTick
  /\ tick' = tick + 1
  /\ UNCHANGED <<lastBeat, phase, sigs, cert, settledTick>>

(* Guardians sign; compromised keys are just keys - signatures accumulate *)
Sign(g) ==
  /\ g \in Guardians
  /\ g \notin sigs
  /\ sigs' = sigs \cup {g}
  /\ UNCHANGED <<tick, lastBeat, phase, cert, settledTick>>

(* Silence + quorum may OPEN proceedings - a signal, nothing more *)
Initiate ==
  /\ phase = "active"
  /\ IsSilent
  /\ QuorumReached
  /\ phase' = "initiated"
  /\ UNCHANGED <<tick, lastBeat, sigs, cert, settledTick>>

(* Any party with standing contests during the window *)
OpenContest ==
  /\ phase = "initiated"
  /\ phase' = "contested"
  /\ UNCHANGED <<tick, lastBeat, sigs, cert, settledTick>>

(* THE LIFE-GAP GATE: only after silence has persisted through the contest *)
(* window does a legal certification attach. Silence alone never settles.  *)
Certify ==
  /\ phase \in {"initiated", "contested"}
  /\ IsSilent
  /\ tick - lastBeat >= Delay + Contest
  /\ cert' = TRUE
  /\ phase' = "certified"
  /\ UNCHANGED <<tick, lastBeat, sigs, settledTick>>

(* Settlement: certified AND quorum. There is deliberately no action that  *)
(* reaches "settled" from silence or from quorum alone.                    *)
Settle ==
  /\ phase = "certified"
  /\ QuorumReached
  /\ phase' = "settled"
  /\ settledTick' = tick
  /\ UNCHANGED <<tick, lastBeat, sigs, cert>>

(* Rollback semantics (Verification Gap OP2): inside the finality window   *)
(* a judiciary clawback returns control to the sovereign.                  *)
Clawback ==
  /\ phase = "settled"
  /\ tick - settledTick <= Finality
  /\ phase' = "active"
  /\ cert' = FALSE
  /\ sigs' = {}
  /\ UNCHANGED <<tick, lastBeat, settledTick>>

Next ==
  \/ Heartbeat
  \/ Tick
  \/ \E g \in Guardians: Sign(g)
  \/ Initiate
  \/ OpenContest
  \/ Certify
  \/ Settle
  \/ Clawback

Spec == Init /\ [][Next]_Vars

(***************************************************************************)
(* Invariants                                                              *)
(***************************************************************************)

TypeOK ==
  /\ tick \in 0..MaxTick
  /\ lastBeat \in 0..MaxTick
  /\ lastBeat <= tick
  /\ phase \in {"active", "initiated", "contested", "certified", "settled"}
  /\ sigs \subseteq Guardians
  /\ cert \in BOOLEAN
  /\ settledTick \in {-1} \cup 0..MaxTick

(* THE theorem, as an invariant: settlement exists only where an LCE was   *)
(* attached AND the quorum signed. No path through the state space reaches *)
(* "settled" from silence alone.                                           *)
NoUnauthorizedSettle ==
  phase = "settled" => cert /\ QuorumReached

(* The LCE never coexists with a live, un-processed estate state: once a   *)
(* certification attaches, the estate is either being settled or settled.  *)
GateMonotonic ==
  cert => phase \in {"certified", "settled"}

=============================================================================
