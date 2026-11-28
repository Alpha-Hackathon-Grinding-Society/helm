// SPDX-License-Identifier: MIT
pragma solidity ^0.8.29;

import { Test } from "forge-std/Test.sol";
import { IPayable } from "@reactive/src/interfaces/IPayable.sol";
import { IERC20 } from "@openzeppelin/token/ERC20/IERC20.sol";
import { HelmVault, ILendingPool, ILpPool } from "../src/HelmVault.sol";
import { MockERC20 } from "../src/mocks/MockERC20.sol";
import { MockEthUsdcPool } from "../src/mocks/MockEthUsdcPool.sol";
import { MockLendingPool } from "../src/mocks/MockLendingPool.sol";

/// @notice The vault's own money paths: the deposit, the withdrawal and the pause.
/// @dev The reactive suite exercises the vault through callbacks. This suite covers the paths the
///      owner drives directly, because those are the branches a value-moving table has to account
///      for and they were not covered by a test of their own.
contract HelmVaultTest is Test {
    address internal constant PROXY = 0x476F44b11F5C942c58f4c8E3d0300E5710743585;

    address internal owner = makeAddr("owner");
    address internal stranger = makeAddr("stranger");
    address internal helm = makeAddr("helm");

    MockERC20 internal usd;
    MockEthUsdcPool internal lpPool;
    MockLendingPool internal lendingPool;
    HelmVault internal vault;

    uint256 internal constant START_PRICE = 2000e18;

    function setUp() public {
        vm.warp(1_700_000_000);

        usd = new MockERC20("Helm USD", "HUSD", owner);
        lpPool = new MockEthUsdcPool(usd, START_PRICE);
        lendingPool = new MockLendingPool(usd, 300, 240);

        vault = new HelmVault(
            IPayable(payable(PROXY)),
            helm,
            IERC20(address(usd)),
            ILendingPool(address(lendingPool)),
            ILpPool(address(lpPool)),
            owner
        );

        vm.prank(owner);
        usd.mint(owner, 1_000e18);
        vm.prank(owner);
        usd.approve(address(vault), type(uint256).max);
    }

    function _deposit(uint256 amount) internal {
        vm.prank(owner);
        vault.deposit(amount);
    }

    function test_TheOwnerCanDepositAndTheFundsAreLentOut() public {
        _deposit(1_000e18);
        assertEq(lendingPool.balanceOf(address(vault)), 1_000e18, "the deposit is supplied to the lending market");
        assertEq(vault.totalValueUsd(), 1_000e18, "the vault counts the supplied balance");
        assertEq(vault.asset().balanceOf(address(vault)), 0, "no idle balance is left behind");
    }

    function test_TheOwnerCanWithdrawPartOfTheVault() public {
        _deposit(1_000e18);
        vm.prank(owner);
        vault.withdraw(400e18, owner);
        assertEq(usd.balanceOf(owner), 400e18, "the owner received the withdrawal");
        assertEq(vault.totalValueUsd(), 600e18, "the vault is worth what is left");
    }

    function test_TheOwnerCanWithdrawEverything() public {
        _deposit(1_000e18);
        vm.prank(owner);
        vault.withdraw(1_000e18, owner);
        assertEq(usd.balanceOf(owner), 1_000e18, "the owner got the whole balance back");
        assertEq(vault.totalValueUsd(), 0, "the vault is empty");
    }

    function test_WithdrawingMoreThanTheVaultHoldsReverts() public {
        _deposit(1_000e18);
        vm.prank(owner);
        vm.expectRevert();
        vault.withdraw(1_000e18 + 1, owner);
    }

    function test_AStrangerCannotDepositOrWithdraw() public {
        vm.prank(owner);
        usd.mint(stranger, 1e18);
        vm.startPrank(stranger);
        usd.approve(address(vault), 1e18);
        vm.expectRevert();
        vault.deposit(1e18);
        vm.expectRevert();
        vault.withdraw(1, stranger);
        vm.stopPrank();
    }

    function test_APausedVaultRefusesDepositsAndCallbacksButLetsTheOwnerLeave() public {
        _deposit(500e18);

        vm.prank(owner);
        vault.setPaused(true);

        // A deposit is a new risk; a paused vault refuses it.
        vm.prank(owner);
        vm.expectRevert();
        vault.deposit(100e18);

        // So is a callback that would move the position.
        vm.prank(helm);
        vm.expectRevert();
        vault.rebalance(helm, 1, 4_000, 4_000, 0, 0);

        // Leaving is not. The owner can always get their money out: the pause is a brake on the
        // agent, not a lock on the user.
        uint256 before = usd.balanceOf(owner);
        vm.prank(owner);
        vault.withdraw(500e18, owner);
        assertEq(usd.balanceOf(owner), before + 500e18, "the owner withdrew while paused");
        assertEq(vault.totalValueUsd(), 0, "the vault is empty");
    }

    function test_PausingEmitsThePauseEvent() public {
        vm.expectEmit(true, false, false, true);
        emit HelmVault.Paused(owner, true);
        vm.prank(owner);
        vault.setPaused(true);
        assertTrue(vault.paused());
    }

    /* ------------------------------------------------------------------------------------------- */
    /*                                 Position move regressions                                      */
    /* ------------------------------------------------------------------------------------------- */

    function _rebalance(uint256 cycleId, uint256 lpShare, uint256 rangeWidth) internal {
        vm.prank(helm);
        vault.rebalance(helm, cycleId, lpShare, rangeWidth, 0, 0);
    }

    function test_A40To30ReductionKeeps30PercentOfTheVaultInLp() public {
        _deposit(1_000e18);
        _rebalance(1, 4_000, 2_000);
        assertApproxEqAbs(lpPool.lpValue(address(vault)), 400e18, 1);

        _rebalance(2, 3_000, 2_000);

        assertApproxEqAbs(lpPool.lpValue(address(vault)), 300e18, 1, "the position was reduced, not closed");
        assertApproxEqAbs(vault.currentLpShareBps(), 3_000, 1);
        assertEq(vault.currentLpShareBps(), vault.lpShareBps(), "the reported share is the actual share");
    }

    function test_AnIncreaseWithMoreIdleThanNeededAddsExactlyTheNeed() public {
        _deposit(1_000e18);
        _rebalance(1, 2_000, 2_000);
        assertApproxEqAbs(lpPool.lpValue(address(vault)), 200e18, 1);

        // Idle cash arrives outside deposit(), so the vault holds 1,500 total and needs 450 in LP.
        vm.prank(owner);
        usd.mint(address(vault), 500e18);
        _rebalance(2, 3_000, 2_000);

        assertApproxEqAbs(lpPool.lpValue(address(vault)), 450e18, 1, "exactly the need was added");
        assertEq(usd.balanceOf(address(vault)), 0, "the rest was lent out, not stranded");
        assertEq(vault.currentLpShareBps(), vault.lpShareBps());
    }

    function test_ARangeChangeReachesThePoolPosition() public {
        _deposit(1_000e18);
        _rebalance(1, 4_000, 4_000);
        (,,, uint256 rangeBefore,,) = lpPool.positionOf(address(vault));
        assertEq(rangeBefore, 4_000);

        _rebalance(2, 4_000, 500);

        (,,, uint256 rangeAfter,,) = lpPool.positionOf(address(vault));
        assertEq(rangeAfter, 500, "the pool position moved to the new range");
        assertEq(vault.currentRangeWidthBps(), 500);
    }

    function test_APartialWithdrawalKeepsTheLpPosition() public {
        _deposit(1_000e18);
        _rebalance(1, 4_000, 2_000);
        assertApproxEqAbs(lpPool.lpValue(address(vault)), 400e18, 1);

        vm.prank(owner);
        vault.withdraw(100e18, owner);

        assertEq(usd.balanceOf(owner), 100e18);
        assertApproxEqAbs(lpPool.lpValue(address(vault)), 400e18, 1, "the LP position stayed open");
        assertEq(vault.totalValueUsd(), 900e18);
    }

    function test_TheReportedShareIsTheActualShareAfterAWithdrawal() public {
        _deposit(1_000e18);
        _rebalance(1, 4_000, 2_000);

        vm.prank(owner);
        vault.withdraw(100e18, owner);

        // 400 LP of 900 total is 4,444 bps, not the 4,000 bps the last callback asked for.
        assertEq(vault.currentLpShareBps(), vault.lpShareBps());
        assertApproxEqAbs(vault.currentLpShareBps(), 4_444, 1);
    }

    function test_AnOutOfOrderCycleRevertsInsteadOfOverwritingTheNewerPosition() public {
        _deposit(1_000e18);
        _rebalance(2, 4_000, 2_000);

        vm.prank(helm);
        vm.expectRevert(abi.encodeWithSelector(HelmVault.StaleCycle.selector, 1, 2));
        vault.rebalance(helm, 1, 0, 2_000, 0, 0);

        assertApproxEqAbs(lpPool.lpValue(address(vault)), 400e18, 1);
    }

    function test_ARequestForAnOlderCycleReverts() public {
        vm.prank(helm);
        vault.requestDecision(helm, 5, 2_000e18, 300, 100);

        vm.prank(helm);
        vm.expectRevert(abi.encodeWithSelector(HelmVault.StaleCycle.selector, 4, 5));
        vault.requestDecision(helm, 4, 2_000e18, 300, 100);
    }

    function test_ARetryOfAnExecutedCycleDoesNotMoveTheMoneyTwice() public {
        _deposit(1_000e18);
        _rebalance(1, 4_000, 2_000);
        assertApproxEqAbs(lpPool.lpValue(address(vault)), 400e18, 1);

        _rebalance(1, 4_000, 2_000);

        assertApproxEqAbs(lpPool.lpValue(address(vault)), 400e18, 1, "the retry was idempotent");
    }

    function test_AStrangerCannotForceCloseTheVaultsLpPosition() public {
        _deposit(1_000e18);
        _rebalance(1, 4_000, 2_000);

        vm.prank(stranger);
        vm.expectRevert("not authorized");
        lpPool.withdrawLiquidity(address(vault));

        assertApproxEqAbs(lpPool.lpValue(address(vault)), 400e18, 1);
    }

    /* ------------------------------------------------------------------------------------------- */
    /*                                  Vault-local envelope check                                    */
    /* ------------------------------------------------------------------------------------------- */

    /// @dev The enforcer applies the envelope first, but the vault holds the money. A bug in the
    ///      enforcer must not be able to move the position outside the envelope the owner signed.
    function test_TheVaultRejectsACallbackOutsideItsOwnLimits() public {
        _deposit(1_000e18);
        vm.prank(owner);
        vault.setLimits(1_000, 6_000, 500, 4_000, 60, 1_000_000, 200, 600);

        vm.prank(helm);
        vm.expectRevert(abi.encodeWithSelector(HelmVault.InvalidShare.selector, 9_000));
        vault.rebalance(helm, 1, 9_000, 2_000, 0, 0);

        vm.prank(helm);
        vm.expectRevert(abi.encodeWithSelector(HelmVault.InvalidRange.selector, 9_000));
        vault.rebalance(helm, 1, 3_000, 9_000, 0, 0);

        // A zero LP share is always allowed: it is the safety exit.
        vm.prank(helm);
        vault.rebalance(helm, 1, 0, 2_000, 0, 0);
        assertEq(vault.currentLpShareBps(), 0);
    }

    /* ------------------------------------------------------------------------------------------- */
    /*                                   Lending interest (C8)                                        */
    /* ------------------------------------------------------------------------------------------- */

    function test_LendingInterestReachesTheVaultsBalance() public {
        _deposit(1_000e18);
        uint256 before = vault.totalValueUsd();

        vm.warp(block.timestamp + 365 days);
        lendingPool.accrue();

        // 300 bps simple interest on 1,000 for one year is 30.
        assertApproxEqAbs(lendingPool.balanceOf(address(vault)), 1_030e18, 1e15);
        assertApproxEqAbs(vault.totalValueUsd() - before, 30e18, 1e15, "the interest is invisible to the vault");
    }

    function test_RequestingADecisionAccruesTheInterest() public {
        _deposit(1_000e18);
        vm.warp(block.timestamp + 365 days);

        // No external accrue call: the vault does it before it publishes the position.
        vm.prank(helm);
        vault.requestDecision(helm, 1, 2_000e18, 300, 100);

        assertApproxEqAbs(vault.totalValueUsd(), 1_030e18, 1e15);
    }

    function test_AccruedInterestIsWithdrawableWhenTheBufferIsFunded() public {
        _deposit(1_000e18);
        vm.warp(block.timestamp + 365 days);
        lendingPool.accrue();

        // The pool's cash is the principal. The operator funds the 30 of interest it promised.
        vm.prank(owner);
        usd.mint(address(this), 30e18);
        usd.approve(address(lendingPool), 30e18);
        lendingPool.fundInterest(30e18);

        vm.prank(owner);
        vault.withdraw(1_030e18, owner);

        assertEq(usd.balanceOf(owner), 1_030e18, "the owner could not withdraw the accrued interest");
        assertEq(vault.totalValueUsd(), 0);
    }
}
