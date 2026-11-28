#!/usr/bin/env python3
"""Is Helm alive right now, and is the evidence file about the run that is alive?

The submission gate used to count rows in a committed file and call that evidence. It
passed while the agent had been dead for twelve hours and forty-two cycles had gone
unanswered: the file was true about the past and silent about the present. A gate that
passes while the system is dead is worse than no gate.

This script is the decision half of that gate. It takes what the chains say — when the
enforcer last reacted, which cycle it is on, which block the agent's last proposal landed
in, where the chain head is — and it reads the evidence file to see how far behind the
run it is. It answers three questions:

  1. has the enforcer stopped reacting (the lREACT reserve ran out, or the subscription
     was dropped)?
  2. has the agent stopped answering (the process died, or the key ran out of gas)?
  3. does the evidence file still describe the live run, or is it a file about the past?

Each answer is one line on stdout: `ok<TAB>message` or `fail<TAB>message<TAB>hint`. The
exit code is 1 if any check failed, so the script can be used on its own.

Usage:
    scripts/liveness.py --cron-topic 0x... --live-cycle 12 --last-react 1700000000 \\
        --now 1700000100 --last-proposal-block 64584330 --base-head 64585130 \\
        [--evidence agent/ledger/chain-events.jsonl] [--blocks-per-second 0.2]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The Reactive cron topics, by their block interval, and the seconds that interval is
# worth on Lasna. The topic is the source of truth for the cadence: the deployment
# record names the one the live contract is subscribed to.
CRON_CADENCE_SECONDS = {
    "0xf02d6ea5c22a71cffe930a4523fcb4f129be6c804db50e4202fb4e0b07ccb514": 1,
    "0x04463f7c1651e6b9774d7f85c85bb94654e3c46ca79b0c16fb16d4183307b687": 10,
    "0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70": 100,
    "0xe20b31294d84c3661ddc8f423abb9c70310d0cf172aa2714ead78029b325e3f4": 1000,
    "0xd214e1d84db704ed42d37f538ea9bf71e44ba28bc1cc088b2f5deca654677a56": 10000,
}

# The enforcer may be quiet for this long before it counts as dead.
MAX_REACT_AGE_SEC = 3600
# How far the evidence file may lag the chain.
EVIDENCE_TOLERANCE_CYCLES = 5


def cadence_seconds(cron_topic: str) -> int:
    """How many seconds one cron tick is worth, from the topic the record names."""
    return CRON_CADENCE_SECONDS.get((cron_topic or "").lower(), 1000)


def agent_age_limit(cadence_sec: int) -> int:
    """How stale the agent's last proposal may be before it counts as dead.

    Four missed cycles is a dead agent. The floor is an hour, so a fast cadence does not
    make the gate twitchy.
    """
    return max(cadence_sec * 4, 3600)


def evidence_last_cycle(path: Path) -> int | None:
    """The highest cycle id in the evidence file, ignoring its header line."""
    try:
        raw = path.read_text()
    except OSError:
        return None
    last = 0
    for line in raw.split("\n"):
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(row, dict) or "_meta" in row:
            continue
        try:
            last = max(last, int(row["cycleId"]))
        except (KeyError, TypeError, ValueError):
            continue
    return last


def checks(
    cron_topic: str,
    live_cycle: int | None,
    last_react: int | None,
    now: int,
    last_proposal_block: int | None,
    base_head: int,
    evidence_cycle: int | None,
    blocks_per_second: float = 0.2,
    last_proposal_at: int | None = None,
    head_at: int | None = None,
) -> list[tuple[str, str, str]]:
    """Every liveness check, as (status, message, hint) triples."""
    out: list[tuple[str, str, str]] = []

    # 1. the enforcer is still reacting
    if last_react is None:
        out.append(("fail", "the enforcer has never reacted", "check the lREACT reserve and the cron subscription"))
    else:
        age = now - last_react
        if age > MAX_REACT_AGE_SEC:
            out.append(
                (
                    "fail",
                    f"the enforcer has not reacted in {age}s",
                    "check the lREACT reserve and the cron subscription",
                )
            )
        else:
            out.append(("ok", f"the enforcer reacted {age}s ago (cycle {live_cycle})", ""))

    # 2. the agent is still answering
    limit = agent_age_limit(cadence_seconds(cron_topic))
    if last_proposal_block is None:
        out.append(
            (
                "fail",
                "no proposal posted in the last 200,000 Base blocks",
                "the agent is not answering cycles; check agent/logs/agent.log",
            )
        )
    else:
        # The block time of a testnet is not a constant worth assuming: the age is read
        # from the blocks' own timestamps whenever the node gives them.
        if last_proposal_at is not None and head_at is not None:
            age = max(0, head_at - last_proposal_at)
        else:
            blocks = max(0, base_head - last_proposal_block)
            age = int(blocks / blocks_per_second)
        if age > limit:
            out.append(
                (
                    "fail",
                    f"the agent's last proposal is {age}s old (block {last_proposal_block}, head {base_head})",
                    "the agent is not keeping up with the cycles; check agent/logs/agent.log",
                )
            )
        else:
            out.append(("ok", f"the agent posted {age}s ago (block {last_proposal_block})", ""))

    # 3. the evidence file is about the live run
    if live_cycle is None:
        out.append(("fail", "the enforcer's cycle counter could not be read", "check the Lasna RPC"))
    elif evidence_cycle is None:
        out.append(
            (
                "fail",
                "no evidence file to compare with the chain",
                "run 'scripts/collect-evidence.py'",
            )
        )
    else:
        gap = live_cycle - evidence_cycle
        if gap > EVIDENCE_TOLERANCE_CYCLES:
            out.append(
                (
                    "fail",
                    f"the evidence file ends at cycle {evidence_cycle} but the enforcer is at cycle {live_cycle}",
                    "re-run scripts/collect-evidence.py",
                )
            )
        else:
            out.append(("ok", f"the evidence file is current (cycle {evidence_cycle} of {live_cycle})", ""))

    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cron-topic", default="")
    parser.add_argument("--live-cycle", type=int, default=None)
    parser.add_argument("--last-react", type=int, default=None)
    parser.add_argument("--now", type=int, default=None)
    parser.add_argument("--last-proposal-block", type=int, default=None)
    parser.add_argument("--base-head", type=int, default=0)
    parser.add_argument("--last-proposal-at", type=int, default=None)
    parser.add_argument("--head-at", type=int, default=None)
    parser.add_argument("--evidence", type=Path, default=ROOT / "agent" / "ledger" / "chain-events.jsonl")
    parser.add_argument("--blocks-per-second", type=float, default=0.2)
    args = parser.parse_args(argv)

    import time

    now = args.now if args.now is not None else int(time.time())
    evidence_cycle = evidence_last_cycle(args.evidence) if args.evidence else None

    results = checks(
        cron_topic=args.cron_topic,
        live_cycle=args.live_cycle,
        last_react=args.last_react,
        now=now,
        last_proposal_block=args.last_proposal_block,
        base_head=args.base_head,
        evidence_cycle=evidence_cycle,
        blocks_per_second=args.blocks_per_second,
        last_proposal_at=args.last_proposal_at,
        head_at=args.head_at,
    )
    failed = 0
    for status, message, hint in results:
        if status == "ok":
            print(f"ok\t{message}")
        else:
            failed += 1
            print(f"fail\t{message}\t{hint}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
