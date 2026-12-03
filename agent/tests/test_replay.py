"""The history replay: real fee yield, a data-chosen calm-to-busy window, honest sizing."""

from helm_agent.data import Bar
from helm_agent.replay import (
    SECONDS_PER_YEAR,
    bar_fee_apr_bps,
    build_steps,
    pick_calm_to_volatile,
    swap_size_for_real_fees,
)

TVL = 10_000_000.0


def bar(ts: int, price: float, apr_bps: float) -> Bar:
    fees = apr_bps / 10_000 * TVL * 900 / SECONDS_PER_YEAR
    return Bar(timestamp=ts, price=price, volume_usd=0.0, fees_usd=fees, swaps=1, tvl_usd=TVL)


def test_bar_fee_apr_round_trips():
    assert abs(bar_fee_apr_bps(bar(0, 1.0, 800)) - 800) < 1e-6
    assert bar_fee_apr_bps(Bar(0, 1.0, 0, 1.0, 1, tvl_usd=0)) == 0.0


def test_the_window_is_calm_below_lending_then_busy():
    bars = []
    ts = 0
    # a busy stretch with no calm before it must not be chosen
    for i in range(8):
        bars.append(bar(ts, 2000 + (i % 2) * 40, 5000)); ts += 900
    # calm: low fees, flat price
    for i in range(4):
        bars.append(bar(ts, 2000 + i, 100)); ts += 900
    # busy: high fees, bigger moves
    for i in range(4):
        bars.append(bar(ts, 2000 + (i % 2) * 30, 1500)); ts += 900
    window = pick_calm_to_volatile(bars, 8, lending_rate_bps=300)
    assert [round(bar_fee_apr_bps(b)) for b in window] == [100] * 4 + [1500] * 4


def test_the_contract_measures_the_mean_real_yield():
    """Fees per swap are scaled to the compressed pace, so fees / depth / time is the mean."""
    pace = 60.0
    aprs = [100, 300, 1500, 2100]
    bars = [bar(i * 900, 2000.0, apr) for i, apr in enumerate(aprs)]
    steps = build_steps(
        bars, depth_usd=TVL, fee_rate_bps=30, target_apr_bps=0, lending_rate_bps=300,
        window_sec=pace * len(bars), real_fees_pace_sec=pace,
    )
    fees = sum(step.swap_usdc / 1e18 * 0.003 for step in steps)
    measured = fees * SECONDS_PER_YEAR * 10_000 / (TVL * pace * len(bars))
    assert abs(measured - sum(aprs) / len(aprs)) < 0.5
    assert swap_size_for_real_fees(bars[0], 0, 30, pace) == 0.0


def test_no_fitting_window_returns_nothing_rather_than_another_window():
    bars = [bar(i * 900, 2000.0 + i, 5000) for i in range(12)]
    assert pick_calm_to_volatile(bars, 8, lending_rate_bps=300) == []


# --- sending: a flaky node must never turn one swap into two -----------------------------

import pytest

from helm_agent import replay as replay_mod
from helm_agent.chain import ChainClient, ChainError

# Foundry's first well-known test key; it holds nothing on any real network.
TEST_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
TEST_ADDR = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"


def fake_node(monkeypatch, fail_broadcasts: int = 0, receipt_status: str = "0x1"):
    sent = []
    state = {"fail": fail_broadcasts, "broadcast": False}

    def rpc(method, params, url, **kwargs):
        if method == "eth_getTransactionCount":
            return "0x7"
        if method == "eth_estimateGas":
            return "0x5208"
        if method == "eth_gasPrice":
            return "0x3b9aca00"
        if method == "eth_sendRawTransaction":
            sent.append(params[0])
            if state["fail"] > 0:
                state["fail"] -= 1
                raise ChainError("eth_sendRawTransaction failed: handshake timed out")
            state["broadcast"] = True
            return "0xhash"
        if method == "eth_getTransactionReceipt":
            return {"status": receipt_status} if state["broadcast"] else None
        raise AssertionError(method)

    monkeypatch.setattr(replay_mod, "rpc_call", rpc)
    monkeypatch.setattr(replay_mod.time, "sleep", lambda *_: None)
    return sent


def client():
    return ChainClient(rpc_url="http://node", chain_id=84532, private_key=TEST_KEY, from_address=TEST_ADDR)


def test_a_failed_broadcast_is_retried_with_the_same_signed_transaction(monkeypatch):
    sent = fake_node(monkeypatch, fail_broadcasts=2)
    tx = replay_mod.send_once(client(), "0x" + "11" * 20, "0x1234")
    assert len(sent) == 3
    assert len(set(sent)) == 1, "a retry must rebroadcast the same bytes, never a new nonce"
    assert tx.startswith("0x") and len(tx) == 66


def test_a_reverted_replay_transaction_fails_loudly(monkeypatch):
    fake_node(monkeypatch, receipt_status="0x0")
    with pytest.raises(ChainError, match="reverted"):
        replay_mod.send_once(client(), "0x" + "11" * 20, "0x1234")


def test_an_interrupted_replay_reports_every_step_that_landed(monkeypatch):
    calls = {"n": 0}

    def flaky_send(c, to, data, attempts=6):
        calls["n"] += 1
        if calls["n"] == 5:  # approve=1, bar 0 price=2 swap=3, bar 1 price=4, bar 1 swap=5
            raise ChainError("node gone")
        return f"0x{calls['n']:064x}"

    monkeypatch.setattr(replay_mod, "send_once", flaky_send)
    monkeypatch.setattr(replay_mod.time, "sleep", lambda *_: None)

    class Dep:
        base_rpc, chain_id, deployer_key, deployer = "http://node", 84532, TEST_KEY, TEST_ADDR
        token, lp_pool, lending_pool = "0x" + "aa" * 20, "0x" + "bb" * 20, "0x" + "cc" * 20

    monkeypatch.setattr(ChainClient, "call_uint", lambda self, to, sig: 300)
    steps = [replay_mod.ReplayStep(timestamp=i, price_e18=10**21, swap_usdc=10**18, rate_bps=300, volume_usd=0.0, fees_usd=0.0) for i in range(3)]
    with pytest.raises(replay_mod.ReplayInterrupted) as caught:
        replay_mod.run_replay(Dep(), steps, pace_sec=0)
    landed = caught.value.results
    assert [r["index"] for r in landed] == [0, 1]
    assert landed[0]["swapTx"] and not landed[1]["swapTx"]
    assert landed[1]["partial"] is True and landed[1]["swapUsdc"] == 0
