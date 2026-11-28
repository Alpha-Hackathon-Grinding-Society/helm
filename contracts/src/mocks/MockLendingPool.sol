// SPDX-License-Identifier: MIT
pragma solidity ^0.8.29;

import { IERC20 } from "@openzeppelin/token/ERC20/IERC20.sol";
import { Math } from "@openzeppelin/utils/math/Math.sol";

interface IMockLendingPool {
    event RateUpdated(uint256 rateBps, uint256 utilizationBps);
    event InterestAccrued(uint256 totalSupplied, uint256 rateBps);

    function deposit(uint256 amount) external returns (uint256 deposited);
    function withdraw(uint256 amount) external returns (uint256 withdrawn);
    function balanceOf(address account) external view returns (uint256);
    function rateBps() external view returns (uint256);
    function utilizationBps() external view returns (uint256);
    function accrue() external;
    function setRate(uint256 rateBps_) external;
}

/// @title MockLendingPool — a lending market that pays a rate and reports it.
/// @notice This is a market simulator, not a lending protocol. It holds the vault's supplied balance,
///         pays simple interest on it, and lets the demo replay historical rate changes by publishing
///         `RateUpdated`, which is what the reactive contract subscribes to.
contract MockLendingPool is IMockLendingPool {
    IERC20 public immutable asset;

    /// @notice Annualised supply rate, in basis points.
    uint256 internal _rateBps;
    /// @notice Utilisation, in basis points. Moves with the rate so the two tell a consistent story.
    uint256 internal _utilizationBps;

    /// @notice Principal scaled to the index at deposit time, 1e18 = 1.0.
    mapping(address => uint256) public principal;
    /// @notice Global interest index, 1e18 = 1.0. Grows with every accrual.
    uint256 public interestIndex = 1e18;
    uint256 public totalSupplied;

    /// @notice Last time interest was accounted for.
    uint256 public lastAccrual;

    address public operator;

    event Deposited(address indexed account, uint256 amount);
    event Withdrawn(address indexed account, uint256 amount);

    constructor(IERC20 asset_, uint256 rateBps_, uint256 utilizationBps_) {
        asset = asset_;
        _rateBps = rateBps_;
        _utilizationBps = utilizationBps_;
        lastAccrual = block.timestamp;
        operator = msg.sender;
    }

    modifier onlyOperator() {
        require(msg.sender == operator, "not operator");
        _;
    }

    /// @notice The annualised supply rate, in basis points.
    function rateBps() external view returns (uint256) {
        return _rateBps;
    }

    /// @notice Current utilisation, in basis points.
    function utilizationBps() external view returns (uint256) {
        return _utilizationBps;
    }

    /// @notice Accrue interest up to now. Called by every interaction and by the vault each cycle.
    function accrue() public {
        uint256 elapsed = block.timestamp - lastAccrual;
        if (elapsed == 0) {
            lastAccrual = block.timestamp;
            return;
        }
        if (totalSupplied == 0) {
            // An empty pool starts a fresh index, so the next depositor is not credited less
            // than they put in.
            interestIndex = 1e18;
            lastAccrual = block.timestamp;
            return;
        }
        // simple interest: supplied * rate * elapsed / (10000 * 365 days)
        uint256 interest = Math.mulDiv(totalSupplied, _rateBps * elapsed, 10_000 * 365 days);
        if (interest > 0) {
            uint256 before = totalSupplied;
            totalSupplied = before + interest;
            // Scale the index by the pool's growth. Every principal grows with it, so the
            // interest reaches the account's balanceOf instead of only the pool total.
            interestIndex = Math.mulDiv(interestIndex, totalSupplied, before);
        }
        lastAccrual = block.timestamp;
        emit InterestAccrued(totalSupplied, _rateBps);
    }

    /// @notice The supplied balance of an account, including every accrual so far.
    function balanceOf(address account) public view returns (uint256) {
        return Math.mulDiv(principal[account], interestIndex, 1e18);
    }

    function deposit(uint256 amount) external returns (uint256 deposited) {
        accrue();
        asset.transferFrom(msg.sender, address(this), amount);
        principal[msg.sender] += Math.mulDiv(amount, 1e18, interestIndex);
        totalSupplied += amount;
        emit Deposited(msg.sender, amount);
        return amount;
    }

    function withdraw(uint256 amount) external returns (uint256 withdrawn) {
        accrue();
        require(balanceOf(msg.sender) >= amount, "insufficient balance");
        principal[msg.sender] -= Math.mulDiv(amount, 1e18, interestIndex, Math.Rounding.Ceil);
        totalSupplied -= amount;
        asset.transfer(msg.sender, amount);
        emit Withdrawn(msg.sender, amount);
        return amount;
    }

    /// @notice The operator funds the interest that `accrue` has promised.
    /// @dev Without this buffer the pool's cash is exactly the depositors' principal, so a
    ///      withdrawal that includes accrued interest would revert.
    function fundInterest(uint256 amount) external onlyOperator {
        asset.transferFrom(msg.sender, address(this), amount);
    }

    /// @notice Publish a new rate. The demo uses this to replay a real rate history.
    function setRate(uint256 rateBps_) external onlyOperator {
        accrue();
        _rateBps = rateBps_;
        // utilisation follows the rate, damped, so the two never contradict each other
        _utilizationBps = (rateBps_ * 8_000) / 10_000;
        emit RateUpdated(rateBps_, _utilizationBps);
    }

    /// @notice Hand the operator role to another address.
    function setOperator(address operator_) external onlyOperator {
        operator = operator_;
    }
}
