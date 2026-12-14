# Liveness Is Cryptographic; Life Is Legal

*You cannot derive life-status from a liveness signal.*

**Position note** · · 2026-11-30 · Companion repository: `the-succession` (TLA+ model, reference implementation, verification evidence).

## 1. The claim

**Liveness is cryptographic; life is legal.** Cryptographic estate-transfer mechanisms make law's most consequential determination — that a person is dead or incapacitated — from the least legal signal there is: key behavior. A dead-man switch infers death from silence. A smart-contract will infers life from a signature. Both then execute an irreversible transfer. This note states the inference as an impossibility-style argument, exhibits its two dual failure modes, and shows them at work in deployed systems — signal-based dead-man switches and the QuadrigaCX collapse, with the Parity multisig freeze treated as an explicit analogy. The mitigation is architectural, not algorithmic: signals may initiate human process; only a legal ruling may terminate it; and custody must be threshold so that no single signal failure is terminal.

## 2. The argument

Let **ℓ** be the legal life-status of a principal — alive, incapacitated, dead — as determined by a jurisdiction **J**. Every known jurisdiction makes these determinations judicial or statutory; they turn on intent, medical nuance, coercion, residence, and procedure — facts and norms that are not cryptographically observable. Let **T** be any predicate computable over cryptographic signals: a heartbeat signature within a window, absence of a check-in before a deadline, a quorum of attestations. Let **P** be a protocol whose irrevocable transfer of authority fires exactly when **T** fires.

**Claim (impossibility-style).** For any such **T** there exist reachable world-states in which **T** and **J** disagree. In one direction, **P** executes a transfer while **J** holds none is warranted — a *wrongful execution*. In the other, **J** warrants a transfer while **T** cannot fire — a *wrongful continuation*. At least one of the two is reachable for any **P**.

*Argument sketch.* Judicial determinations depend on facts outside the signal domain, so the region where **T** and **J** disagree is non-empty for every computable **T**; since **P** fires exactly when **T** fires, a disagreement necessarily becomes a wrongful execution or a wrongful continuation.

The claim is deliberately conservative: no adversary is required, only that law and signal differ *somewhere* — which their constitutive difference guarantees. (Adversaries, of course, can steer world-states into the disagreement region.) Nor is it about weak signals: improving the signal — more heartbeats, biometrics, multi-device check-ins — does not shrink what matters. The disagreement region is produced by the difference in *kind* between a signal and a ruling, not by noise.

One sentence on form: this is a definitional impossibility argument — about computable predicates versus constituted facts — and its force is the construction, not notation. Section 7 gives it machine-checked form for small finite instances; it is not a formal theorem in the model-theoretic sense, and it does not need to be.

## 3. The two failure modes

**Mode I — the dead hand (wrongful execution).** The signal goes silent while the principal is legally alive: the phone is lost, the founder is hospitalized, the owner emigrates, the automation has an outage. **T** fires; succession executes; and because succession is irreversible, no later correction exists. The estate has been transferred by an outage.

**Mode II — the immortal hand (wrongful continuation).** The signal keeps firing after law has terminated the principal: a scheduled job renews the heartbeat, an executor presses the button, a thief with the key checks in. **T** never fires; the estate is cryptographically alive and legally orphaned. Mode II is a freeze rather than a theft — but a freeze with no court-supervised exit.

The modes are duals, and tightening one loosens the other: demanding more liveness evidence makes Mode II likelier (automation and inherited keys produce *perfect* liveness); demanding less makes Mode I likelier. The gap cannot be tuned away; it must be architected around.

## 4. The evidence in deployed systems

**Dead-man switches.** Google's Inactive Account Manager is the most honest deployed design: after a chosen inactivity period (historically 3–18 months) it notifies designated contacts and optionally shares data — and Google never asserts death: the feature is account policy about *inactivity*, not a life-status determination [7]. The signal starts a human process; humans finish it. Decentralized switches that release on timeout inherit the whole gap instead: Sarcophagus (Ethereum + Arweave) encrypts a payload, stores it permanently, and releases it when a resurrection window lapses; the owner extends the window to stay "alive" [8]. Failing to extend while alive executes Mode I; automating the extension after death realizes Mode II. The gap is inherited, not solved.

**Smart-contract wills, and an explicit analogy.** One incident here is best read as an analogy, not an instance of the claim. In November 2017 an uninitialized Parity multisig *library* contract was re-initialized by a stranger and self-destructed — "anyone can kill your contract" [2]; 513,774 ETH, roughly US$150M at then-current prices (later estimates ran higher), became permanently unmovable [3]. No life-status was ever inferred from a signal: it was a code bug. The reason it belongs in this note is the shape of the aftermath — owners alive, willing, and holding their keys, while the legal fact of ownership sat frozen inside an immutable predicate with no concept of legal status and no court-supervised exit. Parity shows what freezing a legal fact into code does when the predicate breaks. Smart-contract wills build that freeze in by design — a life-status determination translated into an on-chain predicate — and the argument in §2 says what follows. (The same contract family had lost ~US$30M to a visibility-bug theft that July, largely white-hat-rescued [3].)

**QuadrigaCX.** When the exchange's founder died in December 2018, the company asserted sole cold-wallet custody, and roughly US$190M (C$190M) owed to ~115,000 users became inaccessible [4]. Ernst & Young's investigation later reported the six "cold wallets" had been empty for months [5]. The instructive part is the epistemics: depositors had to take both the death and the custody claim on faith, because the estate's liveness signal (the founder's operations) and the estate's custodian (the founder's keys) were the same person. Without an independent legal-technical bridge, the succession claim and the death-fact itself are equally unverifiable — Modes I and II collapse into one.

**The industry's own convergence.** When the stakes became real, mature vendors independently arrived at the corollary in §6. Apple's Digital Legacy requires *both* the decedent's death certificate and a Legacy Contact access key [6] — a legal oracle plus a cryptographic capability, neither alone sufficient. Google's legacy-contact flow likewise uses inactivity policy to *start* a process and a death certificate to *decide* it [7]. No serious deployed system asserts death from signals alone: the argument describes a wall the industry has already run into.

## 5. Related work

The nearest neighbor in the literature is the **blockchain oracle problem** — the known fact that chains cannot verify off-chain truth and must import it through oracles — systematized by a mature literature on oracle designs and their trust assumptions [11,13], with roots in the original smart-contract formulation [10], authenticated feeds via trusted hardware [12], and report-averaging schemes [14]. So how is this different? The oracle problem concerns facts that exist independently of the bridge: a price, a weather reading, a signed TLS response. The oracle's task is to *authenticate an observation*, and the celebrated failure modes — stale feeds, manipulation, centralization [11,13] — are one-sided. A legal life-status determination is not an observation. It does not exist before the bridge arrives: it is *constituted* by the judicial process the protocol was trying to skip. No feed can authenticate a fact whose entire content is a ruling not yet rendered; and the failure surface is two-sided — §3's execution/continuation duality, each side tightened by the other — which single-feed integrity analysis does not model. Where oracle-adjacent designs do import human judgment, as in decentralized arbitration of dispute outcomes [15], the judgment is *configured* into the protocol (juries, stakes, appeals as revotes) rather than *constituted* by a court with jurisdiction, standing, and coercive finality; it inherits the gap rather than closing it.

The tighter neighborhood — kept current as a survey in `research/RELATED-WORK.md` — each solving a subset and stopping: time-locked and dead-man's-switch designs (Bitcoin `CLTV`/`CSV`, timed-release crypto [17]) are pure instances of the claim, signal substituting for ruling with both failure modes reachable; social-recovery wallets answer "who holds the shares?" with guardian quorums [9], not "who decides, with standing and appeal, when the holder is gone?"; Shamir sharing and key escrow [1] distribute custody without machinery to adjudicate disputes among custodians; digital-will and estate services are legal-first and crypto-blind, unable to consume a ruling on-chain; and the code/law literature [16] names the two-truths divide without protocol semantics for the life, death, or incapacity of the principal whose authority is in dispute.

## 6. What follows

The compatible architecture is **signals → ruling → execution**.

1. **Liveness signals initiate, never terminate.** Silence or a heartbeat may open a case, start a challenge window, or notify guardians. Execution of a transfer must bind to a *legal ruling* — a death certificate, a probate order, an incapacity declaration — the only artifact that is authoritative in law. Imperfect and slow; but the alternative is an uncorrectable error class.
2. **Threshold custody so no single failure is terminal.** Shamir k-of-n sharing of the key [1] means a lost phone is not a death (Mode I survives without transferring), and a dead principal does not strand the estate behind one key (Mode II survives without freezing).
3. **Design for the clock gap.** Probate takes months; chain finality takes minutes; the clocks cannot be unified by making either faster. The protocol must tolerate the gap: challenge windows, bounded freezes, a reliance ledger for good-faith executions.

## 7. Machine-checked form

The claim is stated as a falsifiable proposition and checked by two independent model checkers on the companion repository's TLA+ modules. `LivenessGap.tla` encodes the naive protocol and asserts `SilenceImpliesDeath`; TLC finds the dead hand — a short witness trace in which the keys go silent while the principal is legally alive — the trace archived as evidence. The guarded model, `SuccessionGate.tla`, gates every transfer on a ruling: TLC verifies all invariants over its full 2,464-state space; with the gate deleted, a violation of `NoDualSovereignty` becomes reachable, also archived. An independent Python finite model-checker re-derives the same picture from scratch: 184 states with all properties holding for the guarded protocol; 964 states with a five-step witness for the ungated one. Two checkers, two languages, same verdict.

## 8. Scope

This is a position note, not a deployment claim. The argument is a category claim — about computable predicates versus judicial determinations — argued by construction; it measures no particular system's error rate. The TLA+ results cover small finite instances; the evidence is documented public friction, not controlled experiment. It is falsifiable in the ordinary way: a deployed signal-triggered succession that produces no wrongful execution or wrongful continuation within its first decade, or a jurisdiction that grants full legal recognition to pure-signal succession without an embedded ruling requirement, would falsify its predictions.

The binding constraint on cryptographic succession is not key mathematics. It is legitimacy — and legitimacy's clock is a court's.

## References

[1] A. Shamir, "How to Share a Secret," *Communications of the ACM* 22(11), pp. 612–613, 1979.
[2] "anyone can kill your contract," `parity-ethereum` issue #6995, November 6, 2017. github.com/openethereum/parity-ethereum/issues/6995
[3] Proskauer, "When Smart Contracts are Outsmarted: The Parity Wallet 'Freeze' and Software Liability in the Internet of Value," 2017.
[4] NPR, "Cryptocurrency Exchange Says It Can't Access $190 Million After CEO Unexpectedly Died," February 4, 2019.
[5] Bloomberg, "Quadriga Crypto Mystery Deepens With 'Cold Wallets' Found Empty," March 1, 2019.
[6] Apple Support, "How to add a Legacy Contact for your Apple Account" — access requires the Legacy Contact access key *and* a death certificate.
[7] Google Support, "About Inactive Account Manager."
[8] Wired, "Sarcophagus Is a Dead Man's Switch for Your Crypto Wallet."
[9] V. Buterin, "Why we need wide adoption of social recovery wallets," January 11, 2021. vitalik.ca/general/2021/01/11/recovery.html
[10] N. Szabo, "Formalizing and Securing Relationships on Public Networks," *First Monday* 2(9), 1997.
[11] G. Caldarelli, J. Ellul, "The Blockchain Oracle Problem in Decentralized Finance — A Multivocal Approach," *Applied Sciences* 11(16):7572, 2021.
[12] F. Zhang, E. Cecchetti, K. Croman, A. Juels, E. Shi, "Town Crier: An Authenticated Data Feed for Smart Contracts," *Proc. ACM CCS*, 2016.
[13] S. Eskandari, M. Salehi, W. C. Gu, J. Clark, "SoK: Oracles from the Ground Truth to Market Manipulation," *Proc. 3rd ACM Conf. on Advances in Financial Technologies (AFT)*, 2021; arXiv:2106.00667.
[14] V. Buterin, "SchellingCoin: A Minimal-Trust Universal Data Feed," Ethereum blog, March 2014.
[15] Kleros whitepaper, 2019. kleros.io
[16] P. De Filippi, A. Wright, *Blockchain and the Law: The Rule of Code*, Harvard University Press, 2018.
[17] R. L. Rivest, A. Shamir, D. A. Wagner, "Time-lock Puzzles and Timed-release Crypto," MIT LCS Technical Memo LCS-TM-603, 1996.
