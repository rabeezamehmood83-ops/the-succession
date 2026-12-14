// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title LifeRulingOracle - Pillar II of the judicial layer.
/// @notice Courts are the ONLY issuers of life-status. There is no function
///         that accepts heartbeats, key-activity scores, or any other
///         cryptographic signal. Theorem 1 (Liveness/Life Gap) as bytecode:
///         a life-status exists only where a court put it.
/// @dev    TESTNET USE ONLY. NOT AUDITED. NOT PRODUCTION.
contract LifeRulingOracle {
    enum Status {
        None,
        Alive,
        Incapacitated,
        Deceased,
        Retired
    }

    struct Ruling {
        address subject;
        Status status;
        uint64 issuedAt;
        uint8 panelSize;
        address court;
    }

    mapping(address => bool) public courts;
    mapping(bytes32 => Ruling) public rulings;
    mapping(address => bytes32) public latestRulingOf;

    event CourtRegistered(address indexed court);
    event CourtDeregistered(address indexed court);
    event RulingIssued(
        bytes32 indexed caseId,
        address indexed subject,
        Status status,
        uint8 panelSize
    );

    error NotRegisteredCourt();
    error RulingExists(bytes32 caseId);
    error SingleJudgeCannotReverse();

    function registerCourt(address court) external {
        // Governance on a real deployment; open on a testnet sandbox.
        courts[court] = true;
        emit CourtRegistered(court);
    }

    function deregisterCourt(address court) external {
        // Models institutional collapse (GA-19): the epoch may be orphaned.
        courts[court] = false;
        emit CourtDeregistered(court);
    }

    function issueRuling(
        bytes32 caseId,
        address subject,
        Status status,
        uint8 panelSize
    ) external {
        if (!courts[msg.sender]) revert NotRegisteredCourt();
        if (rulings[caseId].issuedAt != 0) revert RulingExists(caseId);

        bytes32 prior = latestRulingOf[subject];
        bool priorAdverse = prior != bytes32(0) &&
            rulings[prior].status != Status.Alive &&
            rulings[prior].status != Status.None;
        // GA-14: conflicting or reversing rulings require a panel.
        if (priorAdverse && status == Status.Alive && panelSize < 3) {
            revert SingleJudgeCannotReverse();
        }

        rulings[caseId] = Ruling({
            subject: subject,
            status: status,
            issuedAt: uint64(block.timestamp),
            panelSize: panelSize,
            court: msg.sender
        });
        latestRulingOf[subject] = caseId;
        emit RulingIssued(caseId, subject, status, panelSize);
    }

    /// @notice The only lawful query. There is no `livenessToStatus`.
    function lifeStatus(address subject) external view returns (Status) {
        bytes32 id = latestRulingOf[subject];
        if (id == bytes32(0)) return Status.None;
        return rulings[id].status;
    }
}
