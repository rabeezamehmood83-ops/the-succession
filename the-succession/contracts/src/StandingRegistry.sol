// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title StandingRegistry - Pillar I: who may challenge a succession (GA-01).
/// @notice Standing is granted, audited, revocable - never assumed. A
///         challenge from an unregistered party is impossible to file.
/// @dev    TESTNET USE ONLY. NOT AUDITED. NOT PRODUCTION.
contract StandingRegistry {
    struct Entry {
        string basis;   // why this party may challenge
        uint64 since;
        bool active;
    }

    mapping(address => Entry) public entries;
    address[] public parties;
    address public governance;

    event StandingGranted(address indexed party, string basis);
    event StandingRevoked(address indexed party);

    error NotGovernance();

    constructor() {
        governance = msg.sender;
    }

    function grant(address party, string calldata basis) external {
        if (msg.sender != governance) revert NotGovernance();
        if (!entries[party].active) parties.push(party);
        entries[party] = Entry({basis: basis, since: uint64(block.timestamp), active: true});
        emit StandingGranted(party, basis);
    }

    function revoke(address party) external {
        if (msg.sender != governance) revert NotGovernance();
        entries[party].active = false;
        emit StandingRevoked(party);
    }

    function hasStanding(address party) external view returns (bool) {
        return entries[party].active;
    }

    function partyCount() external view returns (uint256) {
        return parties.length;
    }
}
