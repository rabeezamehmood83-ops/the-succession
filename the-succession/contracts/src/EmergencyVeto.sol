// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title EmergencyVeto - Pillar IV: auditable emergency powers (GA-09/GA-10).
/// @notice A veto MUST carry an expiry at invocation, cannot outlive the
///         sunset horizon, and is void the moment it lapses. "Emergency
///         forever" is rejected by the compiler-visible type discipline of
///         the parameters, not by good intentions.
/// @dev    TESTNET USE ONLY. NOT AUDITED. NOT PRODUCTION.
contract EmergencyVeto {
    struct Veto {
        address actor;
        string reason;
        uint64 invokedAt;
        uint64 expiresAt;
        bool reviewed;
        bool voided;
    }

    uint64 public immutable maxDuration;
    Veto public active;
    bool public hasActive;
    Veto[] public history;

    event Invoked(address indexed actor, string reason, uint64 expiresAt);
    event Reviewed(uint64 indexed invokedAt, address reviewer);
    event Voided(uint64 indexed invokedAt, string cause);

    error VetoActive();
    error ExpiryRequired();          // GA-10: no expiry, no veto
    error ExpiryTooLong();           // GA-10: sunset horizon
    error ExpiryInPast();
    error NothingActive();

    constructor(uint64 maxDurationSeconds) {
        maxDuration = maxDurationSeconds;
    }

    function invoke(address actor, string calldata reason, uint64 duration) external {
        if (hasActive && block.timestamp < active.expiresAt) revert VetoActive();
        if (duration == 0) revert ExpiryRequired();
        if (duration > maxDuration) revert ExpiryTooLong();

        Veto memory v = Veto({
            actor: actor,
            reason: reason,
            invokedAt: uint64(block.timestamp),
            expiresAt: uint64(block.timestamp) + duration,
            reviewed: false,
            voided: false
        });
        active = v;
        hasActive = true;
        history.push(v);
        emit Invoked(actor, reason, v.expiresAt);
    }

    /// @notice Anyone can void a lapsed veto - sunset is permissionless.
    function voidIfExpired() external {
        if (!hasActive) revert NothingActive();
        if (block.timestamp >= active.expiresAt) {
            active.voided = true;
            hasActive = false;
            emit Voided(active.invokedAt, "sunset reached (GA-10)");
        }
    }

    function markReviewed(address reviewer) external {
        if (!hasActive) revert NothingActive();
        active.reviewed = true;
        history[history.length - 1].reviewed = true;
        emit Reviewed(active.invokedAt, reviewer);
    }

    function isActive() external view returns (bool) {
        return hasActive && block.timestamp < active.expiresAt;
    }
}
