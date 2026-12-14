--------------------------- MODULE SuccessionGate ---------------------------
(***************************************************************************)
(* The Succession -- core state machine, formalized.                       *)
(*                                                                         *)
(* The Liveness/Life Gap theorem, encoded: liveness is cryptographic,      *)
(* life is legal. A successor may be activated ONLY after (i) a legal      *)
(* event (death/incapacity) is confirmed by a DIVERSE quorum of legal      *)
(* oracles -- two jurisdictions A and B --, (ii) the dispute window has    *)
(* elapsed, and (iii) no standing dispute is open at activation time.      *)
(* Key possession alone proves nothing; law alone moves nothing on-chain.  *)
(*                                                                         *)
(* DisputeRespect is an ACTION property, so it is checked through the      *)
(* history variable disputeAtAct: the dispute status recorded AT the       *)
(* moment of activation. Remove the guard from Activate and the invariant  *)
(* becomes violable -- which is exactly the theorem demo in                *)
(* succession-theorem.cfg (with the legality guard removed outright).      *)
(* Post-activation disputes are legal events about compensation/rollback   *)
(* (M-04/M-15 machinery) and are modeled in postDispute, not in dispute.   *)
(*                                                                         *)
(* Invariants:                                                             *)
(*   NoDualSovereignty  -- never two live roots (canonical + rogue)        *)
(*   LegalityGate       -- activation implies confirmed legal event        *)
(*   DisputeRespect     -- no activation from an open/upheld dispute       *)
(*                                                                         *)
(* TLC configs: succession.cfg (guarded protocol, invariants hold) and     *)
(* succession-theorem.cfg (legality gate removed -- dual sovereignty       *)
(* becomes reachable; the theorem made mechanical).                        *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANTS
  OraclesA,        \* legal oracles in jurisdiction A
  OraclesB,        \* legal oracles in jurisdiction B
  Successors,      \* e.g. {"legit", "impostor"}
  Threshold,       \* total rulings needed (e.g. 2)
  DisputeWindow,   \* steps between legal confirmation and activation
  MaxStep,         \* state-space bound (e.g. 6)
  GateOn,          \* BOOLEAN: legality gate enabled (FALSE = theorem demo)
  DisputeOn,       \* BOOLEAN: dispute-respect guard enabled
  AllowFork        \* BOOLEAN: rogue registries can exist (M-11 forbids)

VARIABLES
  legalEvent,    \* BOOLEAN: legal layer has confirmed death/incapacity
  rulings,       \* [Oracle -> {0,1}], 1 = ruled "for succession"
  dispute,       \* "none" | "open" | "upheld" | "dismissed" (pre-activation)
  postDispute,   \* BOOLEAN: compensation dispute after activation
  act1,          \* "none" | successor: activation on the CANONICAL registry
  act2,          \* "none" | successor: activation on a ROGUE registry
  forked,        \* BOOLEAN: rogue registry exists
  tLegal,        \* step of legal confirmation
  disputeAtAct,  \* dispute status recorded AT activation ("never" before)
  clock

OracleSet == OraclesA \union OraclesB

Vars == <<legalEvent, rulings, dispute, postDispute, act1, act2, forked,
          tLegal, disputeAtAct, clock>>

TypeOK ==
  /\ legalEvent \in BOOLEAN
  /\ rulings \in [OracleSet -> {0, 1}]
  /\ dispute \in {"none", "open", "upheld", "dismissed"}
  /\ postDispute \in BOOLEAN
  /\ act1 \in Successors \union {"none"}
  /\ act2 \in Successors \union {"none"}
  /\ forked \in BOOLEAN
  /\ tLegal \in Nat
  /\ disputeAtAct \in {"never", "none", "dismissed", "open", "upheld"}
  /\ clock \in Nat

Init ==
  /\ legalEvent = FALSE
  /\ rulings = [o \in OracleSet |-> 0]
  /\ dispute = "none"
  /\ postDispute = FALSE
  /\ act1 = "none"
  /\ act2 = "none"
  /\ forked = FALSE
  /\ tLegal = 0
  /\ disputeAtAct = "never"
  /\ clock = 0

DiversityOK ==
  /\ \E o \in OraclesA : rulings[o] = 1
  /\ \E o \in OraclesB : rulings[o] = 1
  /\ Cardinality({o \in OracleSet : rulings[o] = 1}) >= Threshold

ConfirmLegalEvent ==
  /\ legalEvent = FALSE
  /\ legalEvent' = TRUE
  /\ tLegal' = clock
  /\ clock' = clock + 1
  /\ UNCHANGED <<rulings, dispute, postDispute, act1, act2, forked, disputeAtAct>>

IssueRuling(o) ==
  /\ rulings[o] = 0
  /\ rulings' = [rulings EXCEPT ![o] = 1]
  /\ clock' = clock + 1
  /\ UNCHANGED <<legalEvent, dispute, postDispute, act1, act2, forked, tLegal, disputeAtAct>>

RaiseDispute ==
  /\ dispute = "none"
  /\ act1 = "none"                 \* pre-activation disputes block activation
  /\ dispute' = "open"
  /\ clock' = clock + 1
  /\ UNCHANGED <<legalEvent, rulings, postDispute, act1, act2, forked, tLegal, disputeAtAct>>

UpholdDispute ==
  /\ dispute = "open"
  /\ dispute' = "upheld"
  /\ clock' = clock + 1
  /\ UNCHANGED <<legalEvent, rulings, postDispute, act1, act2, forked, tLegal, disputeAtAct>>

DismissDispute ==
  /\ dispute = "open"
  /\ dispute' = "dismissed"
  /\ clock' = clock + 1
  /\ UNCHANGED <<legalEvent, rulings, postDispute, act1, act2, forked, tLegal, disputeAtAct>>

RaisePostDispute ==
  /\ act1 # "none"
  /\ postDispute = FALSE
  /\ postDispute' = TRUE           \* compensation/rollback track (M-04/M-15)
  /\ clock' = clock + 1
  /\ UNCHANGED <<legalEvent, rulings, dispute, act1, act2, forked, tLegal, disputeAtAct>>

ForkRegistry ==
  /\ AllowFork
  /\ forked = FALSE
  /\ forked' = TRUE
  /\ clock' = clock + 1
  /\ UNCHANGED <<legalEvent, rulings, dispute, postDispute, act1, act2, tLegal, disputeAtAct>>

\* Guarded activation on the canonical registry: the whole theorem in one
\* guard list. (i) legality, (ii) dispute respect, (iii) diversity, (iv) time.
Activate(s) ==
  /\ act1 = "none"
  /\ (GateOn => legalEvent)              \* LegalityGate <- FALSE in demo
  /\ (DisputeOn => dispute \in {"none", "dismissed"})
  /\ DiversityOK                         \* diverse quorum required
  /\ clock - tLegal >= DisputeWindow     \* bounded-vacancy ordering
  /\ act1' = s
  /\ disputeAtAct' = dispute
  /\ clock' = clock + 1
  /\ UNCHANGED <<legalEvent, rulings, dispute, postDispute, act2, forked, tLegal>>

\* Rogue registry: ignores every guard. Reachable only if a fork exists.
RogueActivate(s) ==
  /\ forked = TRUE
  /\ act2 = "none"
  /\ act2' = s
  /\ clock' = clock + 1
  /\ UNCHANGED <<legalEvent, rulings, dispute, postDispute, act1, forked, tLegal, disputeAtAct>>

Tick == /\ clock < MaxStep
        /\ clock' = clock + 1
        /\ UNCHANGED <<legalEvent, rulings, dispute, postDispute, act1, act2,
                       forked, tLegal, disputeAtAct>>

Next ==
  \/ ConfirmLegalEvent
  \/ \E o \in OracleSet : IssueRuling(o)
  \/ RaiseDispute
  \/ UpholdDispute
  \/ DismissDispute
  \/ RaisePostDispute
  \/ ForkRegistry
  \/ \E s \in Successors : Activate(s)
  \/ \E s \in Successors : RogueActivate(s)
  \/ Tick

Spec == Init /\ [][Next]_Vars

\*---------------------------------------------------------------------------
\* Invariants
\*---------------------------------------------------------------------------

NoDualSovereignty ==
  ~(act1 # "none" /\ act2 # "none" /\ act1 # act2)

LegalityGate == (act1 # "none") => legalEvent

\* Action-level property via history: activation never happened while a
\* dispute was open or upheld. ("dismissed" disputes do not block.)
DisputeRespect ==
  (act1 # "none") => disputeAtAct \in {"none", "dismissed"}

\*---------------------------------------------------------------------------
\* Liveness (checked with fairness in a liveness config):
\* once the legal event is confirmed and nothing disputes it, the well-formed
\* succession eventually activates. Note what is NOT claimed: activation
\* cannot be bounded below the LEGAL layer's own latency. Liveness is
\* cryptographic; life is legal.
\*---------------------------------------------------------------------------

ActivationEnabled ==
  /\ legalEvent
  /\ dispute = "none"
  /\ DiversityOK
  /\ clock - tLegal >= DisputeWindow

LiveSpec == Spec /\ WF_Vars(ActivationEnabled /\ (\E s \in Successors : Activate(s)))

=============================================================================
