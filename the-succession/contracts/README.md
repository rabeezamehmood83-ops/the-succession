# The Succession - On-Chain Judicial Layer (TESTNET ONLY)

Four contracts, one per pillar of the judicial architecture
(`docs/JUDICIAL_ARCHITECTURE.md`). They give courts' rulings integrity,
venue pinning and auditability. They do NOT generate legitimacy - Theorem 1
applies to blockchains too.

| Contract | Pillar | Gray areas defended |
|----------|--------|---------------------|
| `src/StandingRegistry.sol` | I - Standing | GA-01 |
| `src/LifeRulingOracle.sol` | II - Rulings | GA-13, GA-14 (panel rule) |
| `src/SuccessionRegistry.sol` | (integration) | GA-08, GA-13, GA-20 |
| `src/EmergencyVeto.sol` | IV - Sunset | GA-09, GA-10 |

Pillar III (adversarial court process) is deliberately NOT a contract:
argument quality, evidence weight and judicial reasoning are off-chain
facts. The chain pins their outcomes, not their content.

## Status: RESEARCH / TESTNET ONLY

- **Not audited.** Do not deploy to mainnet.
- Governance hooks are `msg.sender`-based placeholders for a real DAO or
  court association.
- `SuccessionRegistry.arm` sets `successor = msg.sender` as a placeholder;
  a real deployment wires the quorum root to the off-chain ceremony.

## Zero-cost paths to run them

1. **Foundry (recommended)** - free, local:

```bash
curl -L https://foundry.paradigm.xyz | bash # then: foundryup
forge init --no-git
# copy src/ into your forge project, then:
forge build
forge test # once you add tests
anvil # local testnet at no cost
forge script Deploy --rpc-url http://localhost:8545 --private-key $ANVIL_KEY
```

2. **Remix IDE** - free, in-browser: open
   [remix.ethereum.org](https://remix.ethereum.org), paste the four files,
   compile with solidity 0.8.24, deploy to "VM" or any free testnet
   (Sepolia faucet is free).

3. **Sepolia testnet** - free via public faucets; never fund anything with
   real money for this project.

## Suggested deployment order

```text
1. LifeRulingOracle -> register a court
2. StandingRegistry -> grant standing to test parties
3. SuccessionRegistry -> arm(epoch) with quorumRoot + registerDigest
4. court issues adverse ruling for the principal
5. SuccessionRegistry.effect(rulingCaseId, registerDigest)
6. EmergencyVeto -> exercise sunset discipline (GA-10)
```
