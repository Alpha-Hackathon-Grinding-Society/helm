#!/usr/bin/env python3
"""Write the forecast figures into the documents, from the files the refresh generated.

The grading (docs/FORECAST-GRADING.json, scripts/grade-forecasts.py) and the significance test
(docs/FORECAST-SIGNIFICANCE.json, scripts/forecast-significance.py) are regenerated from the
committed chain record and ledger snapshot on every refresh. This writes what the documents quote
from them, so the quotes describe the same moment:

- the two mean-absolute-error rows (volatility, fee yield: model, last value, EWMA);
- the Diebold-Mariano p range ("Diebold-Mariano p runs from A to B", "Diebold-Mariano p A–B").

The counts (graded on chain, re-graded, "on N live forecasts") are registry rows and are brought
up by scripts/sync-counts.py; the skill sentence itself is checked by the guard. The documents say
the block-bootstrap intervals cross zero: if one stops crossing zero this exits non-zero rather
than leave a sentence the test no longer supports.

    python3 scripts/fill-forecasts.py
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", ROOT / "VERIFY.md"] + [
    Path(extra) for extra in os.environ.get("HELM_CLAIMS_EXTRA", "").split(":") if extra
]
ROWS = {
    "volMaeBps": re.compile(r"([Vv]olatility, annualised \| )\*{0,2}[\d,.]+\*{0,2} \| [\d,.]+ \| [\d,.]+( \|)"),
    "yieldMaeBps": re.compile(r"([Ff]ee yield, annualised \| )\*{0,2}[\d,.]+\*{0,2} \| [\d,.]+ \| [\d,.]+( \|)"),
}
# The prose form in "What's real vs simplified": "volatility A bps against last value B and EWMA C".
PROSE = {
    "volMaeBps": re.compile(r"(volatility )\d+(?:,\d{3})*(?:\.\d+)?( bps against last value )\d+(?:,\d{3})*(?:\.\d+)?( and EWMA )\d+(?:,\d{3})*(?:\.\d+)?"),
    "yieldMaeBps": re.compile(r"(fee yield )\d+(?:,\d{3})*(?:\.\d+)?( bps against last value )\d+(?:,\d{3})*(?:\.\d+)?( and EWMA )\d+(?:,\d{3})*(?:\.\d+)?"),
}
P_RANGE = [
    re.compile(r"(Diebold-Mariano p (?:runs )?from )[\d.]+( to )[\d.]+"),
    re.compile(r"(Diebold-Mariano p )[\d.]+(–)[\d.]+"),
]


def main() -> int:
    grading = json.loads((ROOT / "docs" / "FORECAST-GRADING.json").read_text())
    significance = json.loads((ROOT / "docs" / "FORECAST-SIGNIFICANCE.json").read_text())
    results = list(significance["results"].values())
    if any(r["blockCi95Bps"][0] > 0 or r["blockCi95Bps"][1] < 0 for r in results):
        print("a block-bootstrap interval no longer crosses zero: reword the documents by hand", file=sys.stderr)
        return 1
    low, high = min(r["dmP"] for r in results), max(r["dmP"] for r in results)
    for path in DOCS:
        if not path.exists():
            continue
        text = original = path.read_text()
        for key, rx in ROWS.items():
            m = grading[key]
            text = rx.sub(lambda g: f"{g.group(1)}{m['model']:.1f} | {m['last']:.1f} | {m['ewma']:.1f}{g.group(2)}", text)
        for key, rx in PROSE.items():
            m = grading[key]
            text = rx.sub(lambda g: f"{g.group(1)}{m['model']:.1f}{g.group(2)}{m['last']:.1f}{g.group(3)}{m['ewma']:.1f}", text)
        for rx in P_RANGE:
            text = rx.sub(lambda g: f"{g.group(1)}{low:.2f}{g.group(2)}{high:.2f}", text)
        if text != original:
            path.write_text(text)
            print(f"forecast figures written: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    print(f"forecasts: {grading['gradedOnChain']} graded on chain, {grading['gradedHere']} re-graded "
          f"({grading.get('snapshot')}); Diebold-Mariano p {low:.2f}–{high:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
