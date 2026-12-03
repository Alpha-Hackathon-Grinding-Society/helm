#!/usr/bin/env python3
"""Freeze the v1 run's numbers, derived once from the v1 chain record.

The v1 deployment (vault 0x9ED8…, enforcer 0xf24f…) is finished history. Docs may cite its
numbers, but only on a line marked `(v1)`, and every number on such a line must be one of the
values written here. `scripts/check-claims.py` enforces that; this script is how the values
were obtained, and `agent/tests/test_check_claims.py` re-derives them to prove the file was
not edited by hand.

Usage:
    python3 scripts/freeze-v1.py            # writes deployments/v1-frozen.json
    python3 scripts/freeze-v1.py --check    # exits 1 if the committed file differs
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "agent" / "ledger" / "chain-events-v1.jsonl"
DEPLOYMENT = ROOT / "deployments" / "base-sepolia-v1.json"
OUT = ROOT / "deployments" / "v1-frozen.json"


def longest_unanswered_run(rows: list[dict]) -> tuple[int, int, int]:
    best = (0, 0, 0)
    start = None
    for row in rows + [{"cycleId": None, "outcome": "end"}]:
        if row.get("outcome") == "expired":
            start = row["cycleId"] if start is None else start
            last = row["cycleId"]
            continue
        if start is not None:
            length = last - start + 1
            if length > best[0]:
                best = (length, start, last)
            start = None
    return best


def derive() -> dict:
    rows = sorted(
        (json.loads(line) for line in RECORD.read_text().splitlines() if line.strip()),
        key=lambda row: row.get("cycleId", -1),
    )
    rows = [row for row in rows if "cycleId" in row]
    lasna_blocks = [row[leg]["blockNumber"] for row in rows for leg in ("opened", "evaluated", "rejected", "autonomousExit") if row.get(leg)]
    base_blocks = [row[leg]["blockNumber"] for row in rows for leg in ("requested", "rebalanced") if row.get(leg)]
    opened_at = [row["opened"]["openedAt"] for row in rows if row.get("opened")]
    run_length, run_from, run_to = longest_unanswered_run(rows)
    run_rows = [row for row in rows if run_from <= row["cycleId"] <= run_to]
    day = lambda ts: dt.datetime.fromtimestamp(ts, dt.timezone.utc)
    rebalanced = [row["rebalanced"] for row in rows if row.get("rebalanced")]
    return {
        "source": ["agent/ledger/chain-events-v1.jsonl", "deployments/base-sepolia-v1.json"],
        "blockRanges": {
            "reactiveLasna": [min(lasna_blocks), max(lasna_blocks)],
            "baseSepolia": [min(base_blocks), max(base_blocks)],
        },
        "values": {
            "cyclesOpened": len(rows),
            "fullCycles": sum(1 for row in rows if row.get("fullCycle")),
            "proposalsPosted": sum(1 for row in rows if row.get("posted")),
            "proposalsJudged": sum(1 for row in rows if row.get("evaluated")),
            "proposalsClamped": sum(1 for row in rows if row.get("evaluated") and row["evaluated"]["clampMask"]),
            "proposalsVetoed": sum(1 for row in rows if row.get("evaluated") and row["evaluated"]["clampMask"] & 32),
            "proposalsRefused": sum(1 for row in rows if row.get("rejected")),
            "rebalances": len(rebalanced),
            "rebalancesIntoLp": sum(1 for event in rebalanced if event["lpShareBps"] > 0),
            "autonomousExits": sum(1 for row in rows if row.get("autonomousExit")),
            "exitVolatilityBps": max(row["autonomousExit"]["volBps"] for row in rows if row.get("autonomousExit")),
            "unanswered": sum(1 for row in rows if row.get("outcome") == "expired"),
            "longestUnansweredRun": run_length,
            "longestRunFirstCycle": run_from,
            "longestRunLastCycle": run_to,
            "peakVaultValueUsd": round(max(event["totalValueUsd"] for event in rebalanced) / 1e18, 2),
        },
        "limits": json.loads(DEPLOYMENT.read_text())["limits"],
        "dates": {
            "firstDay": day(min(opened_at)).day,
            "lastDay": day(max(opened_at)).day,
            "longestRunFirstDay": day(run_rows[0]["opened"]["openedAt"]).day,
            "longestRunLastDay": day(run_rows[-1]["opened"]["openedAt"]).day,
            "year": day(min(opened_at)).year,
        },
    }


def main() -> int:
    derived = json.dumps(derive(), indent=1) + "\n"
    if "--check" in sys.argv:
        if OUT.read_text() != derived:
            print("deployments/v1-frozen.json differs from the v1 chain record", file=sys.stderr)
            return 1
        print("deployments/v1-frozen.json matches the v1 chain record")
        return 0
    OUT.write_text(derived)
    print(derived)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
