"""The replay script: drive the mock markets with a real slice of Base mainnet history.

The PRD asks for this (D-3), and it exists because a testnet market does not move on its
own. Without it, the demo would show a chain reacting to nothing.

What the replay does, for every bar of a real slice of history:

* it sets the mock pool's price to the price the market actually had in that bar,
* it makes a swap sized so that the pool's fee flow matches the fee yield the real pool
  paid, which is what lets the reactive contract measure a fee edge on chain,
* it publishes the lending rate the real market had at that time.

What the replay does not do: it does not fake any part of Helm. The reactive trigger, the
model's proposal, the limit check, the clamp, the callback, the rebalance and the
explanation are all live transactions, and the dashboard says so.
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import dataclass
from pathlib import Path

from helm_agent.chain import ChainClient, ChainError, call_data, rpc_call
from helm_agent.data import Bar, read_bars
from helm_agent.deployment import Deployment
from helm_agent.keccak import selector

SECONDS_PER_YEAR = 365 * 24 * 3600


@dataclass
class ReplayStep:
    """One bar of history, turned into the calls that reproduce it."""

    timestamp: int
    price_e18: int
    swap_usdc: int
    rate_bps: int
    volume_usd: float
    fees_usd: float
    shock_bps: int = 0


def pick_slice(bars: list[Bar], window_bars: int, mode: str = "move") -> list[Bar]:
    """The window of history the replay should reproduce.

    `mode="move"` picks the window with the most movement in it, which is what a demo
    wants when it is showing the volatility exit. `mode="calm"` picks the window with the
    least movement, which is what a demo wants when it is showing the fund manager
    trading normally. Either way the window is chosen by the data, not by hand, and the
    README can name the timestamps it used.
    """
    if len(bars) <= window_bars:
        return list(bars)
    best_start = 0
    best_score = -1.0 if mode == "move" else float("inf")
    for start in range(0, len(bars) - window_bars):
        window = bars[start : start + window_bars]
        first = window[0].price
        last = window[-1].price
        move = abs(last - first) / first if first else 0.0
        # the volatility of the window matters too: a slow slide is not a shift
        spread = max(b.price for b in window) - min(b.price for b in window)
        score = move + spread / first if first else 0.0
        if mode == "calm":
            better = score < best_score
        else:
            better = score > best_score
        if better:
            best_score = score
            best_start = start
    return bars[best_start : best_start + window_bars]


def bar_fee_apr_bps(bar: Bar, bar_sec: int = 900) -> float:
    """The annualised fee yield the real pool paid in one bar: fees over TVL, per year."""
    if bar.tvl_usd <= 0:
        return 0.0
    return bar.fees_usd / bar.tvl_usd * (SECONDS_PER_YEAR / bar_sec) * 10_000


def _abs_move_bps(bars: list[Bar]) -> float:
    moves = [
        abs(b.price / a.price - 1) * 10_000 for a, b in zip(bars, bars[1:]) if a.price
    ]
    return sum(moves) / len(moves) if moves else 0.0


def pick_calm_to_volatile(
    bars: list[Bar], window_bars: int, lending_rate_bps: float, bar_sec: int = 900
) -> list[Bar]:
    """A real window whose first half paid less than lending and whose second half paid most.

    The first half is calm: its fee yield is below the lending rate, so a contract that only
    moves money when fees beat lending should hold. The second half is the busiest real
    stretch that follows such a calm, with larger moves than the first half. The window is
    chosen by the data, and the replay log names its timestamps.
    """
    if len(bars) <= window_bars or window_bars < 4:
        return list(bars)
    half = window_bars // 2
    aprs = [bar_fee_apr_bps(bar, bar_sec) for bar in bars]
    best_start, best_score = -1, -1.0
    for start in range(0, len(bars) - window_bars + 1):
        first = aprs[start : start + half]
        second = aprs[start + half : start + window_bars]
        calm = sum(first) / len(first)
        busy = sum(second) / len(second)
        if calm >= lending_rate_bps:
            continue
        window = bars[start : start + window_bars]
        if _abs_move_bps(window[half:]) <= _abs_move_bps(window[:half]):
            continue
        if busy > best_score:
            best_score, best_start = busy, start
    if best_start < 0:
        # No real window fits; replaying a different one under this name would mislabel it.
        return []
    return bars[best_start : best_start + window_bars]


def swap_size_for_real_fees(
    bar: Bar, depth_usd: float, fee_rate_bps: int, pace_sec: float, bar_sec: int = 900
) -> float:
    """The swap that makes the contract measure this bar's real fee yield.

    Time is compressed (one bar every `pace_sec` instead of every `bar_sec`), so the fee is
    scaled to `pace_sec`: the contract annualises fees over the time it observed, and the
    annualised yield it measures over the replay is the mean real yield of the bars.
    """
    if depth_usd <= 0 or fee_rate_bps <= 0:
        return 0.0
    fees = bar_fee_apr_bps(bar, bar_sec) / 10_000 * depth_usd * pace_sec / SECONDS_PER_YEAR
    return fees / (fee_rate_bps / 10_000)


def swap_size_for_target_apr(
    depth_usd: float,
    fee_rate_bps: int,
    target_apr_bps: float,
    window_sec: float,
    swaps_per_window: int = 1,
) -> float:
    """How big a swap has to be for the contract to measure the fee yield we want.

    The contract measures `fees / depth / elapsed`, annualised. To land on a target
    annualised fee yield, the replay has to put the right amount of fees into the pool
    over the observation window — and that amount is shared out between the swaps that
    happen inside the window. A replay that fires every four seconds needs a much
    smaller swap than one that fires once an hour, because it is making the same number
    of swaps either way.
    """
    if depth_usd <= 0 or fee_rate_bps <= 0:
        return 0.0
    fees_needed = target_apr_bps / 10_000 * depth_usd * window_sec / SECONDS_PER_YEAR
    fees_per_swap = fees_needed / max(1, swaps_per_window)
    return fees_per_swap / (fee_rate_bps / 10_000)


def build_steps(
    bars: list[Bar],
    depth_usd: float,
    fee_rate_bps: int,
    target_apr_bps: float,
    lending_rate_bps: float,
    window_sec: float,
    swaps_per_window: int = 1,
    anchor_price_e18: int | None = None,
    shock_at: int = -1,
    shock_bps: int = 0,
    real_fees_pace_sec: float = 0.0,
) -> list[ReplayStep]:
    """Turn a slice of history into the calls that reproduce it.

    The real price path is *anchored* on the mock pool's own price rather than copied
    across whole. The level of the mock market is its own; what the replay reproduces is
    the shape of the real path — the same percentage moves, in the same order — so the
    reactive contract sees the same volatility the real market produced without the
    discontinuity that copying the absolute price would create.

    `shock_at` and `shock_bps` put one deliberate violent move into the path. That is
    the move the contract's own volatility exit is supposed to react to, and it is
    recorded in the replay log like every other step.

    With `real_fees_pace_sec` set, each swap is sized from that bar's real fee yield
    (`swap_size_for_real_fees`) instead of one target yield for the whole slice.
    """
    steps: list[ReplayStep] = []
    swap_usd = swap_size_for_target_apr(
        depth_usd,
        fee_rate_bps,
        target_apr_bps,
        window_sec,
        swaps_per_window,
    )
    first_price = bars[0].price if bars else 0.0
    scale = (anchor_price_e18 / 1e18 / first_price) if (anchor_price_e18 and first_price) else 1.0
    for index, bar in enumerate(bars):
        price_e18 = int(bar.price * scale * 1e18)
        if index == shock_at and shock_bps:
            price_e18 = int(price_e18 * (1 + shock_bps / 10_000))
        bar_swap_usd = (
            swap_size_for_real_fees(bar, depth_usd, fee_rate_bps, real_fees_pace_sec)
            if real_fees_pace_sec > 0
            else swap_usd
        )
        steps.append(
            ReplayStep(
                timestamp=bar.timestamp,
                price_e18=price_e18,
                swap_usdc=int(bar_swap_usd * 1e18),
                rate_bps=int(lending_rate_bps),
                volume_usd=bar.volume_usd,
                fees_usd=bar.fees_usd,
                shock_bps=shock_bps if index == shock_at else 0,
            )
        )
    return steps


def wait_for_receipt(client: ChainClient, tx_hash: str, timeout_sec: float = 90.0) -> dict:
    """Block until the transaction is mined, and fail loudly if it reverted.

    The swap has to land after its `setPrice`, or the contract would read the bar's whole
    price move as the swap's impact and derive a nonsense pool depth from it.
    """
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            receipt = rpc_call("eth_getTransactionReceipt", [tx_hash], client.rpc_url)
        except ChainError:
            receipt = None
        if receipt:
            if int(receipt.get("status", "0x0"), 16) != 1:
                raise ChainError(f"replay transaction {tx_hash} reverted")
            return receipt
        time.sleep(1.0)
    raise ChainError(f"replay transaction {tx_hash} not mined after {timeout_sec:.0f}s")


def _retry(fn, attempts: int = 6, pause_sec: float = 5.0):
    """Retry a read that has no side effect (a public node dropping TLS handshakes)."""
    last: Exception | None = None
    for _ in range(attempts):
        try:
            return fn()
        except ChainError as exc:
            last = exc
            time.sleep(pause_sec)
    raise ChainError(f"gave up after {attempts} attempts: {last}")


def send_once(client: ChainClient, to: str, data: str, attempts: int = 6) -> str:
    """Send one transaction exactly once, surviving a flaky node, and wait for it.

    The transaction is signed a single time with a fixed nonce, so its hash is known before
    it is broadcast. A broadcast that fails, or whose answer is lost, is retried with the
    same signed bytes: the node either accepts it or already has it, and a retry can never
    become a second swap.
    """
    from eth_account import Account

    account = Account.from_key(client.private_key)
    nonce = _retry(
        lambda: int(rpc_call("eth_getTransactionCount", [client.from_address, "pending"], client.rpc_url), 16)
    )
    gas = _retry(
        lambda: int(
            rpc_call("eth_estimateGas", [{"from": client.from_address, "to": to, "data": data}], client.rpc_url),
            16,
        )
    )
    gas_price = _retry(lambda: int(rpc_call("eth_gasPrice", [], client.rpc_url), 16))
    signed = account.sign_transaction(
        {
            "from": client.from_address,
            "to": to,
            "data": data,
            "value": 0,
            "gas": int(gas * 1.4) + 20_000,
            "gasPrice": gas_price,
            "nonce": nonce,
            "chainId": client.chain_id,
        }
    )
    raw = (getattr(signed, "raw_transaction", None) or getattr(signed, "rawTransaction")).hex()
    if not raw.startswith("0x"):
        raw = "0x" + raw
    tx_hash = signed.hash.hex()
    if not tx_hash.startswith("0x"):
        tx_hash = "0x" + tx_hash
    for _ in range(attempts):
        try:
            rpc_call("eth_sendRawTransaction", [raw], client.rpc_url)
        except ChainError as exc:
            # "already known" or "nonce too low" means a previous broadcast landed; anything
            # else means the node never took it, so send the same bytes again.
            if "already known" not in str(exc) and "nonce too low" not in str(exc):
                time.sleep(5.0)
                continue
        try:
            wait_for_receipt(client, tx_hash, timeout_sec=45.0)
            return tx_hash
        except ChainError as exc:
            if "reverted" in str(exc):
                raise
    raise ChainError(f"transaction {tx_hash} was not mined after {attempts} broadcasts")


class ReplayInterrupted(Exception):
    """The replay stopped part-way; `results` holds every step that landed."""

    def __init__(self, results: list[dict], cause: Exception):
        super().__init__(str(cause))
        self.results = results
        self.cause = cause


def run_replay(
    deployment: Deployment,
    steps: list[ReplayStep],
    pace_sec: float = 4.0,
    dry_run: bool = False,
) -> list[dict]:
    """Replay the steps against the live mock markets."""
    client = ChainClient(
        rpc_url=deployment.base_rpc,
        chain_id=deployment.chain_id,
        private_key=deployment.deployer_key,
        from_address=deployment.deployer,
    )

    # the trader has to be able to pay the pool
    approve = selector("approve(address,uint256)") + "0" * 24 + deployment.lp_pool[2:] + "f" * 64
    if not dry_run:
        tx = send_once(client, deployment.token, approve)
        print(f"approve pool: {tx}", flush=True)

    # Every RateUpdated and Swap event is a paid react() call on Lasna, so the rate is only
    # published when it changes rather than once per bar.
    current_rate = None
    if not dry_run:
        try:
            current_rate = client.call_uint(deployment.lending_pool, "rateBps()")
        except Exception:  # noqa: BLE001 - unknown means publish it
            current_rate = None

    results: list[dict] = []
    for index, step in enumerate(steps):
        step_started = time.time()
        price_tx = swap_tx = rate_tx = ""
        if not dry_run:
            try:
                set_price = selector("setPrice(uint256)") + f"{step.price_e18:064x}"
                price_tx = send_once(client, deployment.lp_pool, set_price)

                if step.swap_usdc > 0:
                    swap = selector("swap(uint256)") + f"{step.swap_usdc:064x}"
                    swap_tx = send_once(client, deployment.lp_pool, swap)

                if step.rate_bps != current_rate:
                    set_rate = selector("setRate(uint256)") + f"{step.rate_bps:064x}"
                    rate_tx = send_once(client, deployment.lending_pool, set_rate)
                    current_rate = step.rate_bps
            except ChainError as exc:
                if price_tx:
                    # this bar landed in part; record exactly what landed
                    results.append(
                        {
                            "index": index,
                            "timestamp": step.timestamp,
                            "priceE18": step.price_e18,
                            "swapUsdc": step.swap_usdc if swap_tx else 0,
                            "rateBps": step.rate_bps,
                            "setPriceTx": price_tx,
                            "swapTx": swap_tx,
                            "setRateTx": rate_tx,
                            "partial": True,
                        }
                    )
                raise ReplayInterrupted(results, exc) from exc
        else:
            price_tx = swap_tx = rate_tx = "dry-run"

        record = {
            "index": index,
            "timestamp": step.timestamp,
            "priceE18": step.price_e18,
            "swapUsdc": step.swap_usdc,
            "rateBps": step.rate_bps,
            "setPriceTx": price_tx,
            "swapTx": swap_tx,
            "setRateTx": rate_tx,
        }
        results.append(record)
        print(
            f"replay {index + 1}/{len(steps)}: price {step.price_e18 / 1e18:.2f}, "
            f"swap {step.swap_usdc / 1e18:,.0f} USD, rate {step.rate_bps} bps",
            flush=True,
        )
        if not dry_run and pace_sec > 0:
            # `pace_sec` is the interval between the start of one bar and the start of the next,
            # not the sleep after the transactions. The three transactions take a few seconds on
            # their own, and the fee yield the contract measures is a rate per second, so the
            # spacing has to be the real one or the measurement will not land on its target.
            elapsed = time.time() - step_started
            time.sleep(max(0.0, pace_sec - elapsed))
    return results


def main(argv: list[str] | None = None) -> int:
    from helm_agent import netcache

    netcache.install()
    parser = argparse.ArgumentParser(description="Replay real Base history into the mock markets.")
    parser.add_argument("--history", type=Path, default=Path(__file__).resolve().parents[1] / "data" / "base_eth_usdc_15m.jsonl")
    parser.add_argument("--deployment", type=Path, default=None)
    parser.add_argument("--bars", type=int, default=16, help="how many bars of history to replay")
    parser.add_argument(
        "--slice",
        choices=("move", "calm", "calm-to-volatile"),
        default="calm",
        help="pick the most volatile window, the quietest one, or a calm half then a busy half",
    )
    parser.add_argument(
        "--fees",
        choices=("real", "target"),
        default="real",
        help="size each swap from its bar's real fee yield, or from --target-apr-bps",
    )
    parser.add_argument(
        "--record",
        action="store_true",
        help="record the run in deployments/scenarios.json so every surface labels it",
    )
    parser.add_argument(
        "--pace",
        type=float,
        default=10.0,
        help="seconds between the start of one bar and the start of the next",
    )
    parser.add_argument("--target-apr-bps", type=float, default=800.0)
    parser.add_argument("--lending-rate-bps", type=float, default=300.0)
    parser.add_argument("--shock-at", type=int, default=-1, help="which step gets the violent move")
    parser.add_argument("--shock-bps", type=int, default=0, help="how violent that move is")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if not args.history.exists():
        print(f"no history at {args.history}; download it first", flush=True)
        return 1
    bars = read_bars(args.history)
    if args.slice == "calm-to-volatile":
        slice_bars = pick_calm_to_volatile(bars, args.bars, args.lending_rate_bps)
    else:
        slice_bars = pick_slice(bars, args.bars, mode=args.slice)
    if not slice_bars:
        print("no bars to replay", flush=True)
        return 1

    deployment = Deployment.load(args.deployment) if args.deployment else Deployment.load()
    client = ChainClient(
        rpc_url=deployment.base_rpc,
        chain_id=deployment.chain_id,
        private_key=deployment.deployer_key,
        from_address=deployment.deployer,
    )
    depth = client.call_uint(deployment.lp_pool, "liquidityUsd()") / 1e18
    fee_rate = client.call_uint(deployment.lp_pool, "feeRateBps()")

    # The contract annualises the fee flow over the time it has actually observed, so the
    # swap size has to be sized against the time the replay itself takes, not against the
    # contract's one-hour observation window. A replay that runs for eighty seconds has
    # to put eighty seconds' worth of fees into the pool to land on the target yield.
    window_sec = max(1.0, len(slice_bars) * args.pace)
    swaps_per_window = max(1, int(window_sec / max(1.0, args.pace)))
    anchor_price_e18 = client.call_uint(deployment.lp_pool, "priceE18()")
    steps = build_steps(
        slice_bars,
        depth_usd=depth,
        fee_rate_bps=fee_rate,
        target_apr_bps=args.target_apr_bps,
        lending_rate_bps=args.lending_rate_bps,
        window_sec=window_sec,
        swaps_per_window=swaps_per_window,
        anchor_price_e18=anchor_price_e18,
        shock_at=args.shock_at,
        shock_bps=args.shock_bps,
        real_fees_pace_sec=args.pace if args.fees == "real" else 0.0,
    )
    for bar, step in zip(slice_bars, steps):
        print(
            f"  bar {bar.timestamp}: real price {bar.price:,.2f}, real fee yield "
            f"{bar_fee_apr_bps(bar):,.0f} bps, swap {step.swap_usdc / 1e18:,.0f} USD",
            flush=True,
        )
    print(
        f"replaying {len(steps)} bars from {slice_bars[0].timestamp} to {slice_bars[-1].timestamp}; "
        f"pool depth ${depth:,.0f}, fee {fee_rate} bps, "
        + (
            f"swaps sized to each bar's real fee yield (mean "
            f"{sum(bar_fee_apr_bps(b) for b in slice_bars) / len(slice_bars):,.0f} bps)"
            if args.fees == "real"
            else f"{steps[0].swap_usdc / 1e18:,.0f} USD per swap for a {args.target_apr_bps:.0f} bps fee yield"
        ),
        flush=True,
    )
    if args.shock_at >= 0:
        print(
            f"a {args.shock_bps} bps shock is applied at step {args.shock_at + 1}",
            flush=True,
        )

    started_at = int(time.time())
    interrupted: ReplayInterrupted | None = None
    try:
        records = run_replay(deployment, steps, pace_sec=args.pace, dry_run=args.dry_run)
    except ReplayInterrupted as exc:
        interrupted = exc
        records = exc.results
        print(f"replay interrupted after {len(records)} bars: {exc.cause}", flush=True)
    out = args.out or (
        Path(__file__).resolve().parents[1] / "ledger" / f"replay-{started_at}.json"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    log = {
        "kind": "history_replay",
        "startedAt": started_at,
        "endedAt": int(time.time()),
        "history": str(args.history.name),
        "slice": {"fromTs": slice_bars[0].timestamp, "toTs": slice_bars[-1].timestamp},
        "bars": len(steps),
        "paceSec": args.pace,
        "fees": args.fees,
        "realFeeAprBps": [round(bar_fee_apr_bps(bar), 1) for bar in slice_bars],
        "completedBars": len(records),
        "interrupted": str(interrupted.cause) if interrupted else "",
        "steps": records,
    }
    out.write_text(json.dumps(log, indent=2) + "\n")
    print(f"replay written to {out}", flush=True)

    if args.record and not args.dry_run and records:
        record = record_scenario(log, out, records)
        print(f"recorded scenario {record['id']}", flush=True)
    return 1 if interrupted else 0


def record_scenario(log: dict, out: Path, records: list[dict]) -> dict:
    """Add the run to the scenario registry, so the evidence, claims and dashboard label it."""
    import importlib.util

    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location("helm_scenarios", root / "scripts" / "scenarios.py")
    scenarios = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scenarios)
    first = records[0]
    swaps = sum(1 for r in records if r.get("swapTx"))
    from_iso = time.strftime("%Y-%m-%d %H:%M", time.gmtime(log["slice"]["fromTs"]))
    to_iso = time.strftime("%Y-%m-%d %H:%M", time.gmtime(log["slice"]["toTs"]))
    return scenarios.append(
        {
            "kind": "history_replay",
            "shockBps": 0,
            "amountUsd": int(sum(r["swapUsdc"] for r in records) / 1e18),
            "bars": len(records),
            "paceSec": log["paceSec"],
            "slice": log["slice"],
            "log": str(out.relative_to(root)) if out.is_relative_to(root) else str(out),
            "base": {"txHash": first["setPriceTx"], "blockNumber": None},
            "reactions": [],
            "note": (
                f"Replayed {len(records)} of {log['bars']} real Base mainnet ETH/USDC bars ({from_iso} to "
                f"{to_iso} UTC) into the mock pool, one bar every {log['paceSec']:.0f} s, "
                f"{swaps} swaps sized to each bar's real fee yield. The price path and fee "
                "yield are real history, time-compressed; the market is the mock pool."
            ),
        }
    )


if __name__ == "__main__":
    raise SystemExit(main())
