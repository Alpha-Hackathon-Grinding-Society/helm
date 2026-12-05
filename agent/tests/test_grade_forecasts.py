"""The off-chain forecast re-grade: same scale as the forecast, no look-ahead in the baselines."""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def load():
    spec = importlib.util.spec_from_file_location("helm_grade_forecasts", REPO_ROOT / "scripts" / "grade-forecasts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def bars(n=400, step=900, start=1_800_000_000):
    rows = []
    for i in range(n):
        price = 2000 * math.exp(0.002 * math.sin(i * 0.7) + 0.001 * math.cos(i * 1.3))
        rows.append({"ts": start + i * step, "price": price, "volume_usd": 1000.0 + i,
                     "fees_usd": 0.5 + 0.1 * (i % 7), "swaps": 10, "tvl_usd": 1e6})
    return rows


def snapshot_with(forecast_fn, rows):
    module = load()
    labels = module.compute_forward_labels(module.to_bars(rows), 1.0)
    forecasts = []
    for i in range(310, 390, 5):
        forecasts.append({"cycleId": i, "lastBarTs": rows[i]["ts"],
                          "forecastVolBps": forecast_fn(labels[i, 1]), "forecastYieldBps": forecast_fn(labels[i, 2])})
    events = [{"cycleId": f["cycleId"], "onChainVolErrBps": 0, "onChainRealizedVolBps": 0} for f in forecasts]
    return module, {"events": events, "forecasts": forecasts, "bars": rows}


def test_a_perfect_forecast_scores_zero_and_beats_both_baselines():
    module, snap = snapshot_with(lambda truth: float(truth), bars())
    summary = module.grade(snap)
    assert summary["gradedHere"] == len(snap["forecasts"])
    assert summary["volMaeBps"]["model"] == 0.0 and summary["yieldMaeBps"]["model"] == 0.0
    assert summary["volBest"] == "model" and summary["yieldBest"] == "model"


def test_baselines_never_see_the_hour_they_are_graded_on():
    rows = bars()
    module, snap = snapshot_with(lambda truth: float(truth), rows)
    before = {c["cycleId"]: c for c in module.grade(snap)["cycles"]}
    # Change only bars after each graded cycle's last bar: outcomes move, baselines must not.
    graded = {f["lastBarTs"] for f in snap["forecasts"]}
    shocked = [dict(r) for r in rows]
    for i, row in enumerate(rows):
        if any(0 < row["ts"] - ts <= 3600 for ts in graded) and not any(row["ts"] == ts for ts in graded):
            shocked[i]["price"] *= 1.01 if i % 2 else 0.99
            shocked[i]["fees_usd"] *= 3
    snap["bars"] = shocked
    after = {c["cycleId"]: c for c in module.grade(snap)["cycles"]}
    moved = 0
    for cid, row in before.items():
        moved += row["realized"] != after[cid]["realized"]
    assert moved > 0
    # Graded bars that are not themselves inside another cycle's future keep identical baselines.
    clean = [f for f in snap["forecasts"]
             if not any(0 < f["lastBarTs"] - ts <= 3600 + 3600 for ts in graded if ts != f["lastBarTs"])]
    assert clean
    for f in clean:
        assert before[f["cycleId"]]["last"] == after[f["cycleId"]]["last"]
        assert before[f["cycleId"]]["ewma"] == after[f["cycleId"]]["ewma"]


def test_a_cycle_whose_next_hour_is_not_in_the_history_is_skipped():
    rows = bars()
    module, snap = snapshot_with(lambda truth: float(truth), rows)
    snap["forecasts"].append({"cycleId": 999, "lastBarTs": rows[-1]["ts"], "forecastVolBps": 1.0, "forecastYieldBps": 1.0})
    snap["events"].append({"cycleId": 999, "onChainVolErrBps": 0, "onChainRealizedVolBps": 0})
    assert 999 in module.grade(snap)["skipped"]


def test_a_bar_that_is_still_filling_is_not_used():
    """On 5 December a re-grade read the 06:30 bar at 06:38, while the agent was still filling
    it (113 of its 384 swaps), and graded cycle 566 against it; a later run gave another answer."""
    module = load()
    rows = bars(n=10)
    last = rows[-1]["ts"]
    assert module.closed_bars(rows, now=last + 899) == rows[:-1]
    assert module.closed_bars(rows, now=last + 900) == rows


def test_the_committed_report_reproduces_from_the_committed_inputs():
    """The re-grade depends only on the committed inputs, not on the live history file."""
    import json

    inputs = json.loads((REPO_ROOT / "agent" / "data" / "forecast-grading-inputs.json").read_text())
    module = load()
    assert module.grade(inputs)["gradedHere"] == json.loads((REPO_ROOT / "docs" / "FORECAST-GRADING.json").read_text())["gradedHere"]
