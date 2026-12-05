#!/usr/bin/env python3
"""Is the model's forecast error really lower than the simple baselines'? Test it.

Reads the per-cycle errors written by `scripts/grade-forecasts.py` (docs/FORECAST-GRADING.json)
and, for each forecast (volatility, fee yield) and each baseline (last value, EWMA), computes the
per-cycle loss difference d = |model - realised| - |baseline - realised| (negative = model better):

- the mean difference with a 95% bootstrap interval: 10,000 resamples, seed 20261204, resampling
  cycles independently (as requested), and, as a robustness check, a moving-block bootstrap with
  blocks of 4 cycles, because forecasts 15 minutes apart with a one-hour horizon overlap;
- a Diebold-Mariano test on absolute loss with a Newey-West variance at lag h - 1 = 3 and the
  Harvey-Leybourne-Newbold small-sample correction; the p-value is two-sided, from the normal
  distribution (n = 139, so the t and normal tails agree to the reported precision).

The verdict for a pair is "lower" only when both intervals exclude zero on the model's side and
the DM p-value is below 0.05; "higher" when both exclude zero on the other side; otherwise
"not significant". Writes docs/FORECAST-SIGNIFICANCE.json and docs/FORECAST-SIGNIFICANCE.md.

    python3 scripts/forecast-significance.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GRADING = ROOT / "docs" / "FORECAST-GRADING.json"
OUT_JSON = ROOT / "docs" / "FORECAST-SIGNIFICANCE.json"
OUT_MD = ROOT / "docs" / "FORECAST-SIGNIFICANCE.md"
SEED = 20261204
RESAMPLES = 10_000
BLOCK = 4  # one hour of 15-minute cycles
LAG = BLOCK - 1


def iid_bootstrap(d: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    idx = rng.integers(0, len(d), size=(RESAMPLES, len(d)))
    means = d[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def block_bootstrap(d: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    n = len(d)
    blocks = math.ceil(n / BLOCK)
    starts = rng.integers(0, n - BLOCK + 1, size=(RESAMPLES, blocks))
    idx = (starts[:, :, None] + np.arange(BLOCK)[None, None, :]).reshape(RESAMPLES, -1)[:, :n]
    means = d[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def diebold_mariano(d: np.ndarray, h: int = BLOCK) -> tuple[float, float]:
    n = len(d)
    centred = d - d.mean()
    gamma = [float(np.dot(centred[k:], centred[: n - k]) / n) for k in range(h)]
    variance = gamma[0] + 2 * sum((1 - k / h) * gamma[k] for k in range(1, h))  # Newey-West, Bartlett
    stat = d.mean() / math.sqrt(variance / n)
    stat *= math.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)  # Harvey, Leybourne and Newbold (1997)
    p = math.erfc(abs(stat) / math.sqrt(2))
    return float(stat), float(p)


def verdict(iid: tuple[float, float], block: tuple[float, float], p: float) -> str:
    if iid[1] < 0 and block[1] < 0 and p < 0.05:
        return "lower"
    if iid[0] > 0 and block[0] > 0 and p < 0.05:
        return "higher"
    return "not significant"


def analyse(grading: dict) -> dict:
    cycles = grading["cycles"]
    rng = np.random.default_rng(SEED)
    results = {}
    for k, forecast in enumerate(("volatility", "feeYield")):
        realised = np.array([c["realized"][k] for c in cycles])
        model_err = np.abs(np.array([c["model"][k] for c in cycles]) - realised)
        for baseline in ("last", "ewma"):
            base_err = np.abs(np.array([c[baseline][k] for c in cycles]) - realised)
            d = model_err - base_err
            iid = iid_bootstrap(d, rng)
            block = block_bootstrap(d, rng)
            stat, p = diebold_mariano(d)
            results[f"{forecast}_vs_{baseline}"] = {
                "n": int(len(d)),
                "meanDiffBps": round(float(d.mean()), 1),
                "ci95Bps": [round(iid[0], 1), round(iid[1], 1)],
                "blockCi95Bps": [round(block[0], 1), round(block[1], 1)],
                "dm": round(stat, 2),
                "dmP": round(p, 4),
                "modelBetterShare": round(float(np.mean(d < 0)), 3),
                "verdict": verdict(iid, block, p),
            }
    # The test describes the same moment as the grading it reads: carry the snapshot label.
    return {"snapshot": grading.get("snapshot"), "gradedHere": grading.get("gradedHere"),
            "seed": SEED, "resamples": RESAMPLES, "block": BLOCK, "results": results,
            "allLower": all(r["verdict"] == "lower" for r in results.values())}


LABEL = {"volatility": "Next-hour volatility", "feeYield": "Next-hour fee yield", "last": "last value", "ewma": "EWMA"}


def write(summary: dict) -> None:
    OUT_JSON.write_text(json.dumps(summary, indent=1) + "\n")
    rows = []
    for key, r in summary["results"].items():
        forecast, baseline = key.split("_vs_")
        rows.append(f"| {LABEL[forecast]} vs {LABEL[baseline]} | {r['n']} | {r['meanDiffBps']:.1f} | "
                    f"[{r['ci95Bps'][0]:.1f}, {r['ci95Bps'][1]:.1f}] | [{r['blockCi95Bps'][0]:.1f}, {r['blockCi95Bps'][1]:.1f}] | "
                    f"{r['dm']:.2f} | {r['dmP']:.4f} | {r['verdict']} |")
    OUT_MD.write_text(f"""# Is the forecast error lower than the baselines'?

Generated by `python3 scripts/forecast-significance.py` from `docs/FORECAST-GRADING.json`. Do not edit by hand.
{f"{chr(10)}From the committed ledger snapshot ({summary['snapshot']}): the {summary['gradedHere']} forecasts re-graded there.{chr(10)}" if summary.get('snapshot') else ""}
Per cycle, d = |model − realised| − |baseline − realised| in basis points (negative: the model was closer).
Intervals: {summary['resamples']:,} bootstrap resamples, seed {summary['seed']}; "block" resamples runs of
{summary['block']} cycles, because forecasts 15 minutes apart with a one-hour horizon overlap. DM: Diebold-Mariano
on absolute loss, Newey-West variance at lag {summary['block'] - 1}, Harvey-Leybourne-Newbold correction, two-sided p.
A pair is "lower" only when both intervals exclude zero on the model's side and p < 0.05.

| Comparison | n | Mean difference (bps) | 95% CI | 95% CI, block | DM | p | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(rows)}
""")


def main() -> int:
    summary = analyse(json.loads(GRADING.read_text()))
    write(summary)
    for key, r in summary["results"].items():
        print(key, r["meanDiffBps"], r["ci95Bps"], r["blockCi95Bps"], r["dm"], r["dmP"], r["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
