#!/usr/bin/env python3
"""How often did the agent answer? Counted from the chain record, nothing else.

A cycle counts as answered when the agent's ProposalPosted for it is on Base Sepolia
(`posted` in agent/ledger/chain-events.jsonl, which scripts/collect-evidence.py writes from
both chains). A cycle still inside its 600 s freshness window when the record was collected is
neither answered nor missed yet, and is left out. Three windows are reported:

  * the whole run (every cycle the enforcer opened);
  * the last 24 hours before the record was collected;
  * from the host fix onward (deployments/uptime-fix.json: the first cycle opened after the
    laptop's lid action and WSL's idle shutdown were changed and the VM restarted once). This
    is the headline figure, because it measures the setup the entry now runs on.

Writes docs/UPTIME.json and docs/UPTIME.md.

    python3 scripts/uptime.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "agent" / "ledger" / "chain-events.jsonl"
FIX = ROOT / "deployments" / "uptime-fix.json"
OUTAGES = ROOT / "deployments" / "outages.json"
# the committed snapshot, taken with the chain record; the live file is the agent's own
HOST_GAPS = ROOT / "agent" / "ledger" / "snapshots" / "host-gaps.snapshot.jsonl"
OUT_JSON = ROOT / "docs" / "UPTIME.json"
OUT_MD = ROOT / "docs" / "UPTIME.md"
FRESHNESS_SEC = 600


def summarise(rows: list[dict]) -> dict:
    answered = sum(1 for r in rows if r.get("posted"))
    missed = len(rows) - answered
    return {
        "cycles": len(rows),
        "answered": answered,
        "missed": missed,
        "share": None if not rows else round(answered / len(rows), 4),
        "from": None if not rows else rows[0]["cycleId"],
        "to": None if not rows else rows[-1]["cycleId"],
    }


def missed_by_kind(rows: list[dict], windows: list[dict]) -> dict:
    """Unanswered cycles by the kind of their recorded outage window; uncovered ones are undiagnosed."""
    out = {"host": 0, "error": 0, "declined": 0, "undiagnosed": 0}
    for r in rows:
        if r.get("posted"):
            continue
        window = next((w for w in windows if w["from"] <= r["cycleId"] <= w["to"]), None)
        out[window["kind"] if window else "undiagnosed"] += 1
    return out


def late_answers(rows: list[dict]) -> list[int]:
    """Answered cycles whose proposal reached the contract only after the cycle had expired.

    The agent's ProposalPosted is on Base, so the cycle counts as answered, but the contract had
    already written the cycle off and refused the proposal (CYCLE_MISMATCH). A proposal refused
    while its cycle was still open (cycle 19's STALE refusal) was judged in time and is not late.
    """
    late = []
    for r in rows:
        rejected, expired = r.get("rejected"), r.get("expired")
        if r.get("posted") and rejected and expired and rejected["blockNumber"] > expired["blockNumber"]:
            late.append(r["cycleId"])
    return sorted(late)


def close_gaps(gaps: list[dict], rows: list[dict]) -> list[dict]:
    """Each host gap the agent logged, closed by the first cycle it answered after the gap ended."""
    answered = sorted((r["posted"]["proposedAt"], r["cycleId"]) for r in rows if r.get("posted") and r["posted"].get("proposedAt"))
    out = []
    for gap in gaps:
        g = gap["hostGap"]
        first = next(((at, cycle) for at, cycle in answered if at >= g["end"]), None)
        out.append({
            "kind": g["kind"], "startUtc": g["startUtc"], "endUtc": g["endUtc"], "seconds": g["seconds"],
            "cyclesSkipped": gap.get("cyclesSkipped"),
            "firstAnsweredCycle": None if first is None else first[1],
            "firstAnsweredAt": None if first is None else time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(first[0])),
        })
    return out


def analyse(rows: list[dict], fix: dict | None, windows: list[dict] | None = None, gaps: list[dict] | None = None) -> dict:
    rows = sorted((r for r in rows if r.get("opened")), key=lambda r: r["cycleId"])
    collected = max(r["opened"]["openedAt"] for r in rows)
    # a cycle whose window had not closed when the record was collected is not counted yet
    settled = [r for r in rows if r.get("posted") or r["opened"]["openedAt"] + FRESHNESS_SEC <= collected]
    day = [r for r in settled if r["opened"]["openedAt"] > collected - 86_400]
    since = [r for r in settled if fix and r["cycleId"] >= fix["fixCycle"]]
    return {
        "collectedAt": collected,
        "wholeRun": summarise(settled),
        "last24h": summarise(day),
        "sinceFix": summarise(since) if fix else None,
        "fix": fix,
        # cycle 8 is the autonomous exit: no proposal window was opened, so it is not a miss
        "hostGaps": close_gaps(gaps or [], rows),
        "lateAnswers": late_answers(settled),
        "missedByKind": missed_by_kind([r for r in settled if not r.get("autonomousExit")], windows or []),
    }


def pct(s: dict | None) -> str:
    return "—" if not s or s["share"] is None else f"{s['share']:.1%}"


def gap_text(gaps: list[dict]) -> str:
    if not gaps:
        return "The agent has logged no host gap since it began labelling them (`agent/ledger/snapshots/host-gaps.snapshot.jsonl`)."
    lines = ["Host gaps the agent logged itself (`agent/ledger/snapshots/host-gaps.snapshot.jsonl`), each closed by the first cycle it answered afterwards:", "",
             "| Kind | From | To | Seconds | Cycles skipped | First answered after |", "| --- | --- | --- | --- | --- | --- |"]
    for g in gaps:
        skipped = "none" if not g["cyclesSkipped"] else f"{g['cyclesSkipped'][0]}–{g['cyclesSkipped'][1]}"
        first = "not yet" if g["firstAnsweredCycle"] is None else f"cycle {g['firstAnsweredCycle']} at {g['firstAnsweredAt']}"
        lines.append(f"| {g['kind']} | {g['startUtc']} | {g['endUtc']} | {g['seconds']} | {skipped} | {first} |")
    return "\n".join(lines)


def late_text(summary: dict) -> str:
    late, whole = summary.get("lateAnswers") or [], summary["wholeRun"]
    if not late:
        return "Every answered cycle's proposal reached the contract while its cycle was open."
    cycles = ", ".join(str(c) for c in late[:-1]) + (" and " if len(late) > 1 else "") + str(late[-1])
    return (f"{len(late)} of the {whole['answered']} answers ({'cycles' if len(late) > 1 else 'cycle'} {cycles}) reached the contract after their cycle had "
            f"expired and were refused as `CYCLE_MISMATCH`; {whole['answered'] - len(late)} arrived while their cycle was open.")


def write(summary: dict) -> None:
    OUT_JSON.write_text(json.dumps(summary, indent=1) + "\n")
    stamp = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(summary["collectedAt"]))
    rows = []
    for label, key in (("Since the host fix", "sinceFix"), ("Last 24 hours", "last24h"), ("Whole run", "wholeRun")):
        s = summary[key]
        if not s or not s["cycles"]:
            rows.append(f"| {label} | — | — | — | — |")
            continue
        rows.append(f"| {label} | {s['from']}–{s['to']} | {s['answered']} | {s['missed']} | {pct(s)} |")
    fix = summary["fix"]
    fix_text = ("No host fix is recorded yet." if not fix else
                f"The host fix took effect at {fix['fixAt']} ({fix['what']}); cycle {fix['fixCycle']} is the first cycle opened after it.")
    OUT_MD.write_text(f"""# How often the agent answered

Generated by `python3 scripts/uptime.py` from `agent/ledger/chain-events.jsonl` (collected up to {stamp}). Do not edit by hand.

A cycle is answered when the agent's `ProposalPosted` for it is on Base Sepolia. A cycle still inside its
600 s window when the record was collected is not counted yet. Cycle 8, the contract's autonomous exit,
opened no proposal window, so it is neither answered nor missed. Why each missed window was missed is in
`deployments/outages.json` and `docs/EVIDENCE.md`.

{fix_text}

| Window | Cycles | Answered | Missed | Answered share |
| --- | --- | --- | --- | --- |
{chr(10).join(rows)}

{late_text(summary)}

{gap_text(summary['hostGaps'])}

Unanswered cycles over the whole run, by cause: {summary['missedByKind']['host']} host gap (agent suspended), {summary['missedByKind']['error']} agent error, {summary['missedByKind']['declined']} agent chose not to act, {summary['missedByKind']['undiagnosed']} undiagnosed.
""")


def main() -> int:
    rows = [json.loads(line) for line in RECORD.read_text().splitlines() if line.strip()]
    # With a committed ledger snapshot, count only the cycles up to its last one, so the
    # shares describe the same moment as the snapshot the documents name.
    snapshot = ROOT / "agent" / "ledger" / "snapshots" / "snapshot.json"
    if snapshot.exists():
        through = json.loads(snapshot.read_text())["cycles"]["to"]
        rows = [r for r in rows if not isinstance(r.get("cycleId"), int) or r["cycleId"] <= through]
    fix = json.loads(FIX.read_text()) if FIX.exists() else None
    windows = json.loads(OUTAGES.read_text())["windows"]
    gaps = [json.loads(line) for line in HOST_GAPS.read_text().splitlines() if line.strip()] if HOST_GAPS.exists() else []
    summary = analyse(rows, fix, windows, gaps)
    write(summary)
    for key in ("sinceFix", "last24h", "wholeRun", "missedByKind", "lateAnswers"):
        print(key, summary[key])
    return 0


if __name__ == "__main__":
    sys.exit(main())
