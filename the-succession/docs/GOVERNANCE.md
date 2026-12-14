# The Succession — On-Chain Judiciary & Governance

*. The court is part of the protocol, not above it.*

## 1. Four pillars

1. **A chartered forum.** Every vault's charter binds one jurisdiction at
   creation (F01). Cases open there or nowhere; foreign rulings enter only
   as evidence, ratifiable by the chartered court's own process (comity).
2. **A canonical registry.** Rulings append to one hash-linked, public,
   append-only registry (F05/F13). Two conflicting FINAL outcomes for one
   case cannot both be canonical (INV6); the chain is tamper-evident
   (INV10, `Court.registry_intact`).
3. **Due process with economics.** Challenge windows with bonds (F03),
   bounded appeals, sanctions for abusive filings and expired emergencies
   (F12). Procedure is enforced; abuse is priced.
4. **Bounded discretion.** Emergency powers freeze but never decide (F04,
   INV3); panels are selected deterministically from the charter so capture
   cannot forge them (G18); nullity is the only path to overturn even a
   final ruling (INV2) — and the only path back after succession (G15).

## 2. The fifteen mitigations, mapped to code

| Mitigation | One-line statement | Code | Scenario |
|---|---|---|---|
| F01 | Jurisdiction bound at charter creation | `Charter.jurisdiction`, `Court.file_case` | G02, G14 |
| F02 | Two independent proof channels | `model.Channel`, `SuccessionProtocol.process` | G11, G13 |
| F03 | Challenge window with bond | `window_remaining`, `on_challenge` | G16 |
| F04 | Time-boxed freeze; freeze never transfers | `Court.emergency_freeze`, `tick_freeze` | G04, G17 |
| F05 | Hash-linked canonical ruling registry | `Court._append`, `registry_intact` | G03, G18 |
| F06 | Guardian diversity across jurisdictions | `World.guardians`, charter guidance | G14, G20 |
| F07 | Quorum-decay repair: re-shard + escrow shard | `CustodyVault.reshard/release_escrow` | G07, G22 |
| F08 | Revocation registry after succession | `CustodyVault.revoke` | G05, G15 |
| F09 | Heir proof-of-possession at ceremony | `heir_keys`, `attempt_transfer` | G21 |
| F10 | Dead-man's-switch tiering | `LivenessEngine` | G06 |
| F11 | Dual-key inauguration (heir consent) | `on_consent` + consent gate | G08–G10 |
| F12 | Judicial economics: bonds & sanctions | `Court.sanctions` | G04, G17, G18 |
| F13 | Public hash-linked transparency | registry is public by construction | G19 |
| F14 | Hibernation proof: silence is not death | `on_hibernation_proof` | G06 |
| F15 | Charter amendable only via its own court | `reshard` state gates | G22 |

## 3. Judicial lifecycle of a succession

```
filing ─► case opened in charter forum (standing checked, INV8)
      ─► evidence hashed into the case record (INV10)
      ─► panel selected deterministically from charter (anti-capture)
      ─► rulings appended to the canonical registry (INV6)
      ─► FINAL outcome:
            ALIVE/DISMISSED ─► vault restored to ACTIVE
            DECEASED/INCAP ─► RULING_ESTABLISHED, challenge window opens
                                 ├─ bonded challenge ─► back to CONTESTED
                                 └─ window expires
                                      ─► ceremony: quorum reconstruction
                                         + heir consent + proof-of-possession
                                         ─► SUCCEEDED + revocation (F08)
post-succession: only nullity (legal) can move the vault (INV2);
                 shards-destroyed charters make that restoration impossible
                 by pre-commitment (G05/G15 tradeoff).
```

## 4. Sanctions ledger

The court records, per event: bonds posted at challenge, `emergency_expired`
auto-sanctions when a freeze is never confirmed, and re-affirmation records.
Sanctions are the protocol's only "punishment" — it does not punish persons,
it prices procedure.

## 5. Governance of the protocol itself

Charter migration (new thresholds, guardians, forum) is the protocol's own
succession and obeys the same doctrine: an ACTIVE vault, the principal's
signature, **and a full quorum reconstruction** — the same INV4/INV7 gates
as succession. Mid-flight amendment is refused (G22). There is no
superuser path, by construction: `SuccessionProtocol` exposes no method
that bypasses the gates, and the test engine asserts rejections for every
attempted bypass.
