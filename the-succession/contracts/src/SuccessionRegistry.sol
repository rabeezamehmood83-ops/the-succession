// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title SuccessionRegistry - the on-chain handover record.
/// @notice Registers succession epochs: arm (publish intent + challenge
///         window), effect (requires a Pillar II ruling + challenge window
///         elapsed), dispute handling hooks. The contract records; courts
///         decide. It never reads liveness signals.
/// @dev    TESTNET USE ONLY. NOT AUDITED. NOT PRODUCTION.
interface ILifeRulingOracle {
    function lifeStatus(address subject) external view returns (uint8);
}

contract SuccessionRegistry {
    enum Phase {
        Sealed,
        Armed,
        Effected,
        Reverted
    }

    struct Epoch {
        Phase phase;
        address principal;
        address successor;
        bytes32 quorumRoot;
        bytes32 successionKeyCommitment;
        bytes32 registerDigest;      // GA-20: the rulebook is pinned
        bytes32 triggerRulingCaseId; // GA-13: the ruling, not a signal
        uint64 armedAt;
        uint64 challengeEnd;
    }

    ILifeRulingOracle public immutable oracle;
    mapping(uint256 => Epoch) public epochs;
    uint256 public currentEpoch;
    mapping(uint256 => mapping(address => bool)) public hasDispute;

    event Armed(
        uint256 indexed epoch,
        address indexed principal,
        address indexed successor,
        bytes32 quorumRoot,
        bytes32 registerDigest,
        uint64 challengeEnd
    );
    event Effected(uint256 indexed epoch, bytes32 triggerRulingCaseId);
    event Reverted(uint256 indexed epoch, string reason);
    event DisputeFiled(uint256 indexed epoch, address indexed claimant);

    error EpochNotArmed();
    error ChallengeWindowOpen();
    error NoAdverseRuling();
    error RegisterDigestChanged(); // GA-20
    error DisputePending();        // GA-01 flow
    error DoubleEffect();          // GA-08

    constructor(address oracleAddress) {
        oracle = ILifeRulingOracle(oracleAddress);
        currentEpoch = 1;
    }

    function arm(
        bytes32 quorumRoot,
        bytes32 successionKeyCommitment,
        bytes32 registerDigest,
        uint64 challengeDuration
    ) external {
        uint256 e = currentEpoch;
        Epoch storage epoch = epochs[e];
        epoch.phase = Phase.Armed;
        epoch.principal = msg.sender;
        epoch.successor = msg.sender; // real deployment: governance-set
        epoch.quorumRoot = quorumRoot;
        epoch.successionKeyCommitment = successionKeyCommitment;
        epoch.registerDigest = registerDigest;
        epoch.armedAt = uint64(block.timestamp);
        epoch.challengeEnd = uint64(block.timestamp) + challengeDuration;
        emit Armed(e, msg.sender, msg.sender, quorumRoot, registerDigest,
                   epoch.challengeEnd);
    }

    function fileDispute(address claimant) external {
        Epoch storage epoch = epochs[currentEpoch];
        if (epoch.phase != Phase.Armed) revert EpochNotArmed();
        hasDispute[currentEpoch][claimant] = true;
        emit DisputeFiled(currentEpoch, claimant);
    }

    function effect(bytes32 rulingCaseId, bytes32 registerDigest) external {
        uint256 e = currentEpoch;
        Epoch storage epoch = epochs[e];
        if (epoch.phase != Phase.Armed) revert EpochNotArmed();
        if (block.timestamp < epoch.challengeEnd) revert ChallengeWindowOpen();
        if (registerDigest != epoch.registerDigest) revert RegisterDigestChanged();

        // GA-13 + Theorem 1: an adverse RULING must exist. Status codes
        // mirror LifeRulingOracle.Status: 0 None, 2 Incapacitated,
        // 3 Deceased. Liveness is not consulted - it cannot be, by design.
        uint8 status = oracle.lifeStatus(epoch.principal);
        if (status != 2 && status != 3) revert NoAdverseRuling();

        epoch.phase = Phase.Effected;
        epoch.triggerRulingCaseId = rulingCaseId;
        emit Effected(e, rulingCaseId);
    }

    function revertEpoch(uint256 e, string calldata reason) external {
        // GA-22: a real deployment gates this on a compensation ruling
        // when reliance interests are registered. Kept simple here.
        Epoch storage epoch = epochs[e];
        if (epoch.phase != Phase.Effected) revert EpochNotArmed();
        epoch.phase = Phase.Reverted;
        emit Reverted(e, reason);
    }
}
