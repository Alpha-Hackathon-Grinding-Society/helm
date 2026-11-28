// SPDX-License-Identifier: MIT
pragma solidity ^0.8.29;

import { IERC20 } from "@openzeppelin/token/ERC20/IERC20.sol";
import { SafeERC20 } from "@openzeppelin/token/ERC20/utils/SafeERC20.sol";
import { AbstractCallback } from "@reactive/src/base/AbstractCallback.sol";
import { IPayable } from "@reactive/src/interfaces/IPayable.sol";
import { HelmClamp, HelmAction, HelmLimits } from "./HelmTypes.sol";

interface ILendingPool {
    function deposit(uint256 amount) external returns (uint256 deposited);
    function withdraw(uint256 amount) external returns (uint256 withdrawn);
    function balanceOf(address account) external view returns (uint256);
    function rateBps() external view returns (uint256);
    function accrue() external;
}

interface ILpPool {
    function depositLiquidity(uint256 usdcAmount, uint256 rangeWidthBps, address recipient) external returns (uint256 shares);
    function withdrawLiquidity(address recipient) external returns (uint256 usdcOut);
    function lpValue(address holder) external view returns (uint256);
    function sharesOf(address holder) external view returns (uint256);
    function priceE18() external view returns (uint256);
}

/// @title HelmVault — holds the user's funds, their approved limits, and the LP position.
/// @notice This contract lives on the destination chain (Base Sepolia). It is the only place funds live,
///         and it is the only contract that can move them. It never trusts the model: the model may post a
///         proposal, and nothing else.
/// @dev Money-moving entry points accept two callers only: the Reactive callback proxy, and the
///      reactive contract itself. Both are pinned at construction; neither can be changed later.
contract HelmVault is AbstractCallback {
    using SafeERC20 for IERC20;

    /* ------------------------------------------------------------------------------------------- */
    /*                                        Events                                                    */
    /* ------------------------------------------------------------------------------------------- */

    /// @notice A cycle was opened and the model is expected to answer.
    event DecisionRequested(
        uint256 indexed cycleId,
        uint256 priceE18,
        uint256 rateBps,
        uint256 volBps,
        uint256 currentLpShareBps,
        uint256 totalValueUsd,
        uint256 requestedAt
    );
    /// @notice The model posted a proposal. The reactive contract reads this.
    /// @dev `proposer` is indexed on purpose: the reactive contract pins the registered agent address
    ///      and refuses any proposal that did not come from it.
    event ProposalPosted(
        address indexed proposer,
        uint256 indexed cycleId,
        uint256 lpShareBps,
        uint256 rangeWidthBps,
        uint256 forecastVolBps,
        uint256 forecastYieldBps,
        uint256 proposedAt
    );
    /// @notice The vault moved its position.
    event Rebalanced(
        uint256 indexed cycleId,
        uint256 lpShareBps,
        uint256 rangeWidthBps,
        uint256 lpValueUsd,
        uint256 totalValueUsd,
        uint8 action,
        uint8 clampMask
    );
    /// @notice The user's risk envelope changed.
    event LimitsUpdated(
        uint256 lpShareMinBps,
        uint256 lpShareMaxBps,
        uint256 rangeWidthMinBps,
        uint256 rangeWidthMaxBps,
        uint256 cooldownSec,
        uint256 volExitLevelBps,
        uint256 minTradeBps,
        uint256 freshnessSec
    );
    /// @notice The vault was paused or unpaused.
    event Paused(address indexed owner, bool paused);
    /// @notice Funds were added to the vault.
    event Deposited(address indexed owner, uint256 amount, uint256 totalValueUsd);
    /// @notice Funds left the vault.
    event Withdrawn(address indexed owner, uint256 amount, uint256 totalValueUsd);
    /// @notice The registered agent address changed.
    event AgentChanged(address indexed previous, address indexed current);
    /// @notice The position after a move, with the *actual* values the vault holds.
    /// @dev This is the event the enforcer mirrors. It is emitted after every move, including
    ///      owner deposits and withdrawals (cycleId 0), so the mirror never has to guess.
    event PositionSynced(
        uint256 indexed cycleId,
        uint256 lpShareBps,
        uint256 rangeWidthBps,
        uint256 lpValueUsd,
        uint256 totalValueUsd
    );

    /* ------------------------------------------------------------------------------------------- */
    /*                                        Errors                                                   */
    /* ------------------------------------------------------------------------------------------- */

    error NotOwner(address caller);
    error NotAgent(address caller);
    error VaultPaused();
    error CycleAlreadyUsed(uint256 cycleId);
    error StaleCycle(uint256 cycleId, uint256 lastCycleId);
    error LimitsNotSet();
    error InvalidLimits();
    error InvalidAgent();
    error ZeroAmount();
    error AmountTooLarge(uint256 amount, uint256 total);
    error InvalidShare(uint256 lpShareBps);
    error InvalidRange(uint256 rangeWidthBps);

    /* ------------------------------------------------------------------------------------------- */
    /*                                       Storage                                                   */
    /* ------------------------------------------------------------------------------------------- */

    /// @notice The vault asset. A test-only ERC-20 with 18 decimals.
    IERC20 public immutable asset;
    /// @notice The mock lending market the vault lends into.
    ILendingPool public immutable lendingPool;
    /// @notice The mock ETH/USD pool the vault takes liquidity in.
    ILpPool public immutable lpPool;

    address public owner;
    address public agent;

    HelmLimits public limits;
    bool public limitsSet;
    bool public paused;

    /// @notice LP share the vault currently holds, in basis points.
    uint256 public currentLpShareBps;
    /// @notice LP range half-width the vault currently uses, in basis points.
    uint256 public currentRangeWidthBps;

    /// @notice The last cycle id the vault accepted a rebalance for.
    uint256 public lastExecutedCycleId;
    /// @notice Cycle ids the vault has already executed. A cycle can only be spent once.
    mapping(uint256 => bool) public usedCycleId;
    /// @notice The last cycle the vault was asked about.
    uint256 public lastRequestedCycleId;

    /* ------------------------------------------------------------------------------------------- */
    /*                                     Construction                                                */
    /* ------------------------------------------------------------------------------------------- */

    constructor(
        IPayable callbackProxy_,
        address callbackSender_,
        IERC20 asset_,
        ILendingPool lendingPool_,
        ILpPool lpPool_,
        address owner_
    ) payable AbstractCallback(callbackProxy_, callbackSender_) {
        asset = asset_;
        lendingPool = lendingPool_;
        lpPool = lpPool_;
        owner = owner_;
    }

    /* ------------------------------------------------------------------------------------------- */
    /*                                      Owner surface                                              */
    /* ------------------------------------------------------------------------------------------- */

    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        _;
    }

    modifier whenNotPaused() {
        if (paused) revert VaultPaused();
        _;
    }

    /// @notice Approve the risk envelope. The user reviews these in plain English and signs once.
    function setLimits(
        uint256 lpShareMinBps,
        uint256 lpShareMaxBps,
        uint256 rangeWidthMinBps,
        uint256 rangeWidthMaxBps,
        uint256 cooldownSec,
        uint256 volExitLevelBps,
        uint256 minTradeBps,
        uint256 freshnessSec
    ) external onlyOwner {
        if (lpShareMinBps > lpShareMaxBps || lpShareMaxBps > 10_000) revert InvalidLimits();
        if (rangeWidthMinBps > rangeWidthMaxBps || rangeWidthMaxBps > 10_000) revert InvalidLimits();
        if (rangeWidthMinBps == 0 || lpShareMaxBps == 0) revert InvalidLimits();
        if (cooldownSec == 0 || freshnessSec == 0) revert InvalidLimits();

        limits = HelmLimits({
            lpShareMinBps: lpShareMinBps,
            lpShareMaxBps: lpShareMaxBps,
            rangeWidthMinBps: rangeWidthMinBps,
            rangeWidthMaxBps: rangeWidthMaxBps,
            cooldownSec: cooldownSec,
            volExitLevelBps: volExitLevelBps,
            minTradeBps: minTradeBps,
            freshnessSec: freshnessSec
        });
        limitsSet = true;

        emit LimitsUpdated(
            lpShareMinBps,
            lpShareMaxBps,
            rangeWidthMinBps,
            rangeWidthMaxBps,
            cooldownSec,
            volExitLevelBps,
            minTradeBps,
            freshnessSec
        );
    }

    /// @notice Register the agent address. The agent may post proposals and nothing else.
    function setAgent(address agent_) external onlyOwner {
        if (agent_ == address(0)) revert InvalidAgent();
        emit AgentChanged(agent, agent_);
        agent = agent_;
    }

    /// @notice Pause or unpause. While paused, no funds move.
    function setPaused(bool paused_) external onlyOwner {
        paused = paused_;
        emit Paused(msg.sender, paused_);
    }

    /// @notice Settle the callback fees the proxy has charged this vault.
    /// @dev The callback proxy charges the *recipient* for each callback. A vault with unpaid callback
    ///      debt stops receiving callbacks, so the rebalance loop would stop. Send value with the call
    ///      to top the reserve up.
    function coverDebt() external payable onlyOwner {
        _coverDebt();
    }

    /// @notice Add funds. They are lent out immediately.
    function deposit(uint256 amount) external onlyOwner whenNotPaused {
        if (amount == 0) revert ZeroAmount();
        asset.safeTransferFrom(msg.sender, address(this), amount);
        _depositLending(amount);
        currentLpShareBps = lpShareBps();
        emit Deposited(msg.sender, amount, totalValueUsd());
        emit PositionSynced(
            0, currentLpShareBps, currentRangeWidthBps, lpPool.lpValue(address(this)), totalValueUsd()
        );
    }

    /// @notice Withdraw funds. The owner can leave at any time.
    /// @dev The withdrawal is paid from idle cash and lending first. The LP position is only
    ///      touched when those two cannot cover it, and even then the vault re-enters the same
    ///      share of what remains, so a partial withdrawal never closes the position by surprise.
    function withdraw(uint256 amount, address to) external onlyOwner {
        if (amount == 0) revert ZeroAmount();
        uint256 total = totalValueUsd();
        if (amount > total) revert AmountTooLarge(amount, total);

        uint256 lpShareBefore = lpShareBps();
        uint256 idle = asset.balanceOf(address(this));
        uint256 fromLending = amount > idle ? amount - idle : 0;
        uint256 lendingBalance = lendingPool.balanceOf(address(this));

        if (fromLending <= lendingBalance) {
            if (fromLending > 0) lendingPool.withdraw(fromLending);
            asset.safeTransfer(to, amount);
        } else {
            lpPool.withdrawLiquidity(address(this));
            uint256 available = asset.balanceOf(address(this));
            uint256 stillNeeded = amount > available ? amount - available : 0;
            if (stillNeeded > 0) lendingPool.withdraw(stillNeeded);
            asset.safeTransfer(to, amount);

            uint256 remainingTotal = totalValueUsd();
            uint256 targetLp = (remainingTotal * lpShareBefore) / 10_000;
            uint256 cash = asset.balanceOf(address(this));
            uint256 toPool = targetLp < cash ? targetLp : cash;
            if (toPool > 0 && currentRangeWidthBps > 0) {
                _depositLp(toPool, currentRangeWidthBps);
            }
            uint256 leftover = asset.balanceOf(address(this));
            if (leftover > 0) _depositLending(leftover);
        }

        currentLpShareBps = lpShareBps();
        emit Withdrawn(to, amount, totalValueUsd());
        emit PositionSynced(
            0, currentLpShareBps, currentRangeWidthBps, lpPool.lpValue(address(this)), totalValueUsd()
        );
    }

    /* ------------------------------------------------------------------------------------------- */
    /*                                       Agent surface                                             */
    /* ------------------------------------------------------------------------------------------- */

    modifier onlyAgent() {
        if (msg.sender != agent) revert NotAgent(msg.sender);
        _;
    }

    /// @notice Post a proposal. This is the only thing the agent key can do.
    /// @dev The proposal carries no authority. The reactive contract reads this event on Lasna, checks it
    ///      against the user's limits and its own on-chain arithmetic, and decides what happens next.
    function postProposal(
        uint256 cycleId,
        uint256 lpShareBps,
        uint256 rangeWidthBps,
        uint256 forecastVolBps,
        uint256 forecastYieldBps
    ) external onlyAgent {
        emit ProposalPosted(msg.sender, cycleId, lpShareBps, rangeWidthBps, forecastVolBps, forecastYieldBps, block.timestamp);
    }

    /* ------------------------------------------------------------------------------------------- */
    /*                                    Callback surface                                             */
    /* ------------------------------------------------------------------------------------------- */

    /// @dev Accepts a call from the Reactive callback proxy (with the reactive contract's address injected
    ///      as the first argument) or a direct call from the reactive contract. Nothing else gets in.
    modifier onlyReactive(address reactive_) {
        if (msg.sender != _CALLBACK_SENDER) {
            _onlyServiceProvider();
            _onlyCallbackSender(reactive_);
        }
        _;
    }

    /// @notice A cycle was opened. The model listens for this event.
    function requestDecision(
        address reactive_,
        uint256 cycleId,
        uint256 priceE18,
        uint256 rateBps,
        uint256 volBps
    ) external onlyReactive(reactive_) whenNotPaused {
        if (cycleId <= lastRequestedCycleId) revert StaleCycle(cycleId, lastRequestedCycleId);
        lastRequestedCycleId = cycleId;
        // Credit the lending interest before the enforcer and the agent read the position.
        // Without this the 300 bps lending leg is invisible until someone touches the pool.
        lendingPool.accrue();
        emit DecisionRequested(
            cycleId, priceE18, rateBps, volBps, lpShareBps(), totalValueUsd(), block.timestamp
        );
    }

    /// @notice Move the position to the target split. The only path that moves funds.
    /// @dev The callback can be retried by the enforcer after a lost receipt. A retry of a cycle
    ///      that already executed re-emits the sync event when the position is already at the
    ///      target; it never moves the money twice.
    function rebalance(
        address reactive_,
        uint256 cycleId,
        uint256 lpShareBps_,
        uint256 rangeWidthBps,
        uint8 action,
        uint8 clampMask
    ) external onlyReactive(reactive_) whenNotPaused {
        if (usedCycleId[cycleId]) {
            uint256 actual = lpShareBps();
            uint256 diff = actual > lpShareBps_ ? actual - lpShareBps_ : lpShareBps_ - actual;
            if (diff <= 50 && currentRangeWidthBps == rangeWidthBps) {
                emit PositionSynced(
                    cycleId, actual, rangeWidthBps, lpPool.lpValue(address(this)), totalValueUsd()
                );
                return;
            }
            revert CycleAlreadyUsed(cycleId);
        }
        // Callbacks can arrive out of order or be retried after a delay. A cycle older than the
        // last executed one must never overwrite the newer position.
        if (cycleId <= lastExecutedCycleId) revert StaleCycle(cycleId, lastExecutedCycleId);

        // The enforcer applies the envelope, but the vault holds the money. Checking the same
        // envelope here makes one enforcer bug non-catastrophic. A zero LP share is always
        // allowed: it is the safety exit.
        if (limitsSet) {
            if (
                lpShareBps_ != 0
                    && (lpShareBps_ < limits.lpShareMinBps || lpShareBps_ > limits.lpShareMaxBps)
            ) {
                revert InvalidShare(lpShareBps_);
            }
            if (rangeWidthBps < limits.rangeWidthMinBps || rangeWidthBps > limits.rangeWidthMaxBps) {
                revert InvalidRange(rangeWidthBps);
            }
        }

        usedCycleId[cycleId] = true;
        lastExecutedCycleId = cycleId;

        // Credit the interest this position earned before measuring what the vault is worth.
        lendingPool.accrue();
        uint256 total = totalValueUsd();
        if (total == 0) revert ZeroAmount();

        uint256 currentLp = lpPool.lpValue(address(this));

        // A range change means leaving the position and entering it again at the new width: the
        // mock pool keeps the range of an existing position, so a variable update would lie.
        if (rangeWidthBps != currentRangeWidthBps && currentLp > 0) {
            lpPool.withdrawLiquidity(address(this));
            currentLp = 0;
            total = totalValueUsd();
        }

        uint256 targetLp = (total * lpShareBps_) / 10_000;

        if (targetLp > currentLp) {
            uint256 need = targetLp - currentLp;
            uint256 idle = asset.balanceOf(address(this));
            if (idle < need) {
                lendingPool.withdraw(need - idle);
            }
            uint256 available = asset.balanceOf(address(this));
            uint256 toPool = need < available ? need : available;
            if (toPool > 0) {
                _depositLp(toPool, rangeWidthBps);
            }
            uint256 leftover = asset.balanceOf(address(this));
            if (leftover > 0) {
                _depositLending(leftover);
            }
        } else if (targetLp < currentLp) {
            // There is no partial exit in the pool interface, so leave and re-enter the target.
            lpPool.withdrawLiquidity(address(this));
            uint256 received = asset.balanceOf(address(this));
            uint256 toPool = targetLp < received ? targetLp : received;
            uint256 toLend = received - toPool;
            if (toPool > 0) {
                _depositLp(toPool, rangeWidthBps);
            }
            if (toLend > 0) {
                _depositLending(toLend);
            }
        }

        currentRangeWidthBps = rangeWidthBps;
        // Report what the vault actually holds, not the target the callback asked for.
        currentLpShareBps = lpShareBps();
        emit PositionSynced(
            cycleId,
            currentLpShareBps,
            currentRangeWidthBps,
            lpPool.lpValue(address(this)),
            totalValueUsd()
        );
        emit Rebalanced(
            cycleId,
            currentLpShareBps,
            rangeWidthBps,
            lpPool.lpValue(address(this)),
            totalValueUsd(),
            action,
            clampMask
        );
    }

    /* ------------------------------------------------------------------------------------------- */
    /*                                      Internal helpers                                           */
    /* ------------------------------------------------------------------------------------------- */

    /// @dev Approve exactly what the venue is about to pull, then reset the allowance. A max
    ///      approval would let a compromised venue drain the vault's whole balance.
    function _depositLending(uint256 amount) internal {
        asset.forceApprove(address(lendingPool), amount);
        lendingPool.deposit(amount);
        asset.forceApprove(address(lendingPool), 0);
    }

    function _depositLp(uint256 amount, uint256 rangeWidthBps) internal {
        asset.forceApprove(address(lpPool), amount);
        lpPool.depositLiquidity(amount, rangeWidthBps, address(this));
        asset.forceApprove(address(lpPool), 0);
    }

    /* ------------------------------------------------------------------------------------------- */
    /*                                         Views                                                    */
    /* ------------------------------------------------------------------------------------------- */

    /// @notice The vault's total value in USD units.
    function totalValueUsd() public view returns (uint256) {
        return asset.balanceOf(address(this)) + lendingPool.balanceOf(address(this)) + lpPool.lpValue(address(this));
    }

    /// @notice The vault's LP share of its own value, in basis points.
    function lpShareBps() public view returns (uint256) {
        uint256 total = totalValueUsd();
        if (total == 0) return 0;
        return (lpPool.lpValue(address(this)) * 10_000) / total;
    }

    /// @notice The vault's lending share of its own value, in basis points.
    function lendingShareBps() public view returns (uint256) {
        uint256 total = totalValueUsd();
        if (total == 0) return 0;
        return (lendingPool.balanceOf(address(this)) * 10_000) / total;
    }

    /// @notice The ETH/USD price the mock pool last traded at, in 1e18.
    function priceE18() external view returns (uint256) {
        return lpPool.priceE18();
    }

    /// @notice The mock lending rate, in basis points.
    function rateBps() external view returns (uint256) {
        return lendingPool.rateBps();
    }
}
