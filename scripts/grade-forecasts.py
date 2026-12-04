#!/usr/bin/env python3
"""Re-grade Helm's posted forecasts on the scale and the market they actually forecast.

The enforcer on Lasna grades every forecast on chain (`ForecastGraded`), but it compares
the model's *annualised* forecast for the real Base mainnet ETH/USDC pool with a *per-step*
average of absolute returns on the scripted Base Sepolia pool: two scales and two markets,
so its running error is not a measure of skill. The contract is frozen, so this script
grades the same cycles off-chain instead:

- the cycles are exactly the ones the enforcer graded (its `ForecastGraded` events);
- each forecast is the value the agent posted on chain for that cycle (the agent's ledger);
- the outcome is the label the model was trained to predict
  (`helm_agent.features.compute_forward_labels`: the next hour of the real pool,
  annualised volatility and annualised fee yield, both in basis points);
- two baselines are graded on the same cycles, using only bars the model had already seen:
  **last value** (the same measure over the trailing hour) and **EWMA**
  (RiskMetrics, lambda 0.94 per 15-minute bar).

Usage:
    python scripts/grade-forecasts.py            # offline, from the committed snapshot
    python scripts/grade-forecasts.py --refresh  # read the events from Lasna, the live ledger and
                                                 # the full history, then rewrite the snapshot

Writes `agent/data/forecast-grading-inputs.json` (with --refresh), `docs/FORECAST-GRADING.json`
and `docs/FORECAST-GRADING.md`.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agent"))

from helm_agent.data import Bar  # noqa: E402
from helm_agent.features import (  # noqa: E402
    HOURS_PER_YEAR,
    _bars_for,
    annualise_fee_yield,
    bar_hours,
    compute_forward_labels,
    compute_raw_features,
)

SNAPSHOT = ROOT / "agent" / "data" / "forecast-grading-inputs.json"
OUT_JSON = ROOT / "docs" / "FORECAST-GRADING.json"
OUT_MD = ROOT / "docs" / "FORECAST-GRADING.md"
DEPLOYMENT = ROOT / "deployments" / "base-sepolia.json"
LEDGER = ROOT / "agent" / "ledger" / "cycles-v2.jsonl"
HISTORY = ROOT / "agent" / "data" / "base_eth_usdc_15m.jsonl"

# keccak256("ForecastGraded(uint256,uint256,uint256,uint256,uint256)")
FORECAST_GRADED = "0x86de38025673309e1edbd7827e9b3a5fdc68a16e20dfab1761117e397e316fd3"
MAX_LOG_RANGE = 30_000  # the Lasna RPC refuses wider eth_getLogs ranges
EWMA_LAMBDA = 0.94
WARMUP_BARS = 300


def rpc(url: str, method: str, params: list) -> object:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    request = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        reply = json.load(response)
    if "error" in reply:
        raise RuntimeError(f"{method}: {reply['error']}")
    return reply["result"]


def fetch_graded_events(deployment: dict) -> list[dict]:
    reactive = deployment["reactive"]
    url, address = reactive["rpc"], reactive["address"]
    start = int(reactive["deploymentBlock"])
    latest = int(rpc(url, "eth_blockNumber", []), 16)
    events = []
    for low in range(start, latest + 1, MAX_LOG_RANGE):
        high = min(latest, low + MAX_LOG_RANGE - 1)
        logs = rpc(url, "eth_getLogs", [{
            "address": address, "topics": [FORECAST_GRADED],
            "fromBlock": hex(low), "toBlock": hex(high),
        }])
        for log in logs:
            words = [int(log["data"][2 + 64 * i: 2 + 64 * (i + 1)], 16) for i in range(4)]
            events.append({
                "cycleId": int(log["topics"][1], 16),
                "tx": log["transactionHash"],
                "block": int(log["blockNumber"], 16),
                "onChainVolErrBps": words[0],
                "onChainRateErrBps": words[1],
                "onChainRealizedVolBps": words[2],
                "onChainRealizedRateBps": words[3],
            })
    events.sort(key=lambda e: e["cycleId"])
    return events


def refresh() -> dict:
    deployment = json.loads(DEPLOYMENT.read_text())
    events = fetch_graded_events(deployment)
    rows = {}
    for line in LEDGER.read_text().splitlines():
        if line.strip():
            row = json.loads(line)
            rows[row["cycleId"]] = row
    forecasts = []
    for event in events:
        row = rows.get(event["cycleId"])
        model = (row or {}).get("model") or {}
        if "forecastVolBps" not in model:
            continue
        forecasts.append({
            "cycleId": event["cycleId"],
            "postedTx": (row.get("posted") or {}).get("txHash"),
            "lastBarTs": int(model["lastBarTs"]),
            "forecastVolBps": round(float(model["forecastVolBps"]), 4),
            "forecastYieldBps": round(float(model["forecastYieldBps"]), 4),
        })
    history = [json.loads(line) for line in HISTORY.read_text().splitlines() if line.strip()]
    first = min(f["lastBarTs"] for f in forecasts)
    index = next(i for i, b in enumerate(history) if b["ts"] >= first)
    bars = history[max(0, index - WARMUP_BARS):]
    snapshot = {"enforcer": deployment["reactive"]["address"], "events": events,
                "forecasts": forecasts, "bars": bars}
    SNAPSHOT.write_text(json.dumps(snapshot, separators=(",", ":")) + "\n")
    return snapshot


def to_bars(rows: list[dict]) -> list[Bar]:
    return [Bar(timestamp=int(r["ts"]), price=float(r["price"]), volume_usd=float(r["volume_usd"]),
                fees_usd=float(r["fees_usd"]), swaps=int(r["swaps"]),
                liquidity=float(r.get("liquidity", 0.0)), tvl_usd=float(r.get("tvl_usd", 0.0)))
            for r in rows]


def grade(snapshot: dict) -> dict:
    bars = to_bars(snapshot["bars"])
    hours = bar_hours(bars)
    horizon = _bars_for(1.0, hours)
    labels = compute_forward_labels(bars, 1.0)
    _, log_returns = compute_raw_features(bars, 300.0)
    fees = np.array([b.fees_usd for b in bars])
    tvl = np.array([b.tvl_usd for b in bars])
    per_bar_yield = np.array([annualise_fee_yield(f, t, hours) for f, t in zip(fees, tvl)])
    annualiser = math.sqrt(HOURS_PER_YEAR / hours) * 10_000

    # EWMA state after each bar, using only that bar and earlier ones.
    ewma_var = np.zeros(len(bars))
    ewma_yield = np.zeros(len(bars))
    var, fee = float(log_returns[1] ** 2), float(per_bar_yield[0])
    for i in range(len(bars)):
        if i > 0:
            var = EWMA_LAMBDA * var + (1 - EWMA_LAMBDA) * float(log_returns[i]) ** 2
        fee = EWMA_LAMBDA * fee + (1 - EWMA_LAMBDA) * float(per_bar_yield[i])
        ewma_var[i], ewma_yield[i] = var, fee

    by_ts = {b.timestamp: i for i, b in enumerate(bars)}
    graded, skipped = [], []
    for f in snapshot["forecasts"]:
        i = by_ts.get(f["lastBarTs"])
        if i is None or i < horizon or math.isnan(labels[i, 1]):
            skipped.append(f["cycleId"])
            continue
        trailing = slice(i - horizon + 1, i + 1)
        depth = tvl[trailing][tvl[trailing] > 0]
        graded.append({
            "cycleId": f["cycleId"],
            "realizedVolBps": float(labels[i, 1]),
            "realizedYieldBps": float(labels[i, 2]),
            "model": (f["forecastVolBps"], f["forecastYieldBps"]),
            "last": (float(np.std(log_returns[trailing], ddof=1)) * annualiser,
                     annualise_fee_yield(float(fees[trailing].sum()), float(depth.mean()) if len(depth) else 0.0,
                                         horizon * hours)),
            "ewma": (math.sqrt(ewma_var[i]) * annualiser, float(ewma_yield[i])),
        })

    def mae(name: str, k: int, key: str) -> float:
        return float(np.mean([abs(g[name][k] - g[key]) for g in graded]))

    summary = {
        "gradedOnChain": len(snapshot["events"]),
        "gradedHere": len(graded),
        "skipped": skipped,
        "volMaeBps": {n: round(mae(n, 0, "realizedVolBps"), 1) for n in ("model", "last", "ewma")},
        "yieldMaeBps": {n: round(mae(n, 1, "realizedYieldBps"), 1) for n in ("model", "last", "ewma")},
        "onChainMeanVolErrBps": round(float(np.mean([e["onChainVolErrBps"] for e in snapshot["events"]])), 1),
        "onChainMeanRealizedVolBps": round(float(np.mean([e["onChainRealizedVolBps"] for e in snapshot["events"]])), 1),
        "meanForecastVolBps": round(float(np.mean([f["forecastVolBps"] for f in snapshot["forecasts"]])), 1),
        "firstCycle": min(g["cycleId"] for g in graded),
        "lastCycle": max(g["cycleId"] for g in graded),
    }
    summary["cycles"] = [
        {"cycleId": g["cycleId"], "realized": [round(g["realizedVolBps"], 2), round(g["realizedYieldBps"], 2)],
         "model": [round(x, 2) for x in g["model"]], "last": [round(x, 2) for x in g["last"]],
         "ewma": [round(x, 2) for x in g["ewma"]]}
        for g in graded
    ]
    for kind in ("volMaeBps", "yieldMaeBps"):
        scores = summary[kind]
        summary[kind.replace("MaeBps", "Best")] = min(scores, key=scores.get)
    return summary


def verdict(scores: dict, best: str) -> str:
    who = {"model": "the model", "last": "the last-value baseline", "ewma": "the EWMA baseline"}[best]
    return f"{who} has the lowest mean error on this sample"


def write_report(summary: dict) -> None:
    OUT_JSON.write_text(json.dumps(summary, indent=1) + "\n")
    v, y = summary["volMaeBps"], summary["yieldMaeBps"]
    OUT_MD.write_text(f"""# Forecast grading, re-computed on the forecast's own scale

Generated by `python scripts/grade-forecasts.py` from `agent/data/forecast-grading-inputs.json`.
Do not edit by hand.

**Why the on-chain number is not a skill measure.** The enforcer grades each forecast against a
per-step average of absolute returns on the scripted Base Sepolia pool, while the model forecasts the
annualised next-hour volatility of the real Base mainnet ETH/USDC pool: two scales and two markets.
On chain, the mean volatility "error" is {summary['onChainMeanVolErrBps']:.1f} bps against a mean
forecast of {summary['meanForecastVolBps']:.1f} bps and a mean on-chain "realised" value of
{summary['onChainMeanRealizedVolBps']:.1f} bps.

**What this file measures.** The {summary['gradedHere']} cycles the enforcer graded
({summary['gradedOnChain']} `ForecastGraded` events; {len(summary['skipped'])} skipped because the
following hour was not in the history yet), cycles {summary['firstCycle']}–{summary['lastCycle']}, each
graded against the next hour of the real pool, with two baselines that see only the same past bars.
Mean absolute error, in basis points (lower is better):

| Forecast | Model | Last value | EWMA (λ 0.94) |
| --- | --- | --- | --- |
| Next-hour volatility, annualised | {v['model']:.1f} | {v['last']:.1f} | {v['ewma']:.1f} |
| Next-hour fee yield, annualised | {y['model']:.1f} | {y['last']:.1f} | {y['ewma']:.1f} |

Volatility: {verdict(v, summary['volBest'])}. Fee yield: {verdict(y, summary['yieldBest'])}.
Whether a difference is larger than chance is tested in `docs/FORECAST-SIGNIFICANCE.md`
(`scripts/forecast-significance.py`); only that file's verdict may be quoted as skill.
""")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--refresh", action="store_true", help="re-read Lasna, the ledger and the history")
    args = parser.parse_args(argv)
    snapshot = refresh() if args.refresh else json.loads(SNAPSHOT.read_text())
    summary = grade(snapshot)
    write_report(summary)
    print(json.dumps({k: summary[k] for k in ("gradedOnChain", "gradedHere", "volMaeBps", "yieldMaeBps")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
