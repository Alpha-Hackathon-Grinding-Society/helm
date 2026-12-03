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
