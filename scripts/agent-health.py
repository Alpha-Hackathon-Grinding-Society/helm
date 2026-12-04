#!/usr/bin/env python3
"""Is the agent answering cycles? Asked of the chain, written where a person will see it.

"The process is running" is not the same as "cycles are being answered": on 3-4 December the
supervisor was up while the laptop slept and the agent answered nothing for hours. This check
ignores the process entirely. It reads the vault on Base Sepolia for the agent's last
`ProposalPosted` and for the cycles the vault was asked about (`DecisionRequested`):

  * the agent is DOWN when no proposal has landed for --down-after minutes (default 45: two
    consecutive cycles at the enforcer's ~17-minute cadence; one skip can be an honest refusal);
  * the answered share is the cycles the agent proposed for, over the cycles the vault was asked
    about, in the last 24 hours.

Every run overwrites a status file (agent/logs/health.json), appends one line to
agent/logs/health.log ("ok ..." or "ALERT agent not answering ..."), prints the same line (so
journald has it when a systemd timer runs this), and exits 1 when the agent is down.

    python3 scripts/agent-health.py [--down-after 45] [--hours 24]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEPLOYMENT = ROOT / "deployments" / "base-sepolia.json"
STATUS = ROOT / "agent" / "logs" / "health.json"
LOG = ROOT / "agent" / "logs" / "health.log"
# keccak256 of the vault's event signatures (contracts/src/HelmVault.sol)
CHUNK = 45_000  # the public node refuses ranges over 50,000 blocks


def topic(signature: str) -> str:
    try:
        from eth_hash.auto import keccak
        return "0x" + keccak(signature.encode()).hex()
    except Exception:  # noqa: BLE001 - fall back to the agent's pure-python keccak
        sys.path.insert(0, str(ROOT / "agent"))
        from helm_agent.keccak import keccak256  # type: ignore
        return "0x" + keccak256(signature.encode()).hex()


def rpc(url: str, method: str, params: list):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    last = None
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "User-Agent": "helm-health/0.1"})
            with urllib.request.urlopen(request, timeout=20) as response:
                payload = json.loads(response.read())
            if "error" in payload:
                raise RuntimeError(payload["error"])
            return payload["result"]
        except Exception as exc:  # noqa: BLE001 - retried, then reported
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"{method}: {last}")


def logs(url: str, vault: str, topic0: str, start: int, end: int) -> list[dict]:
    out: list[dict] = []
    for lo in range(start, end + 1, CHUNK):
        hi = min(end, lo + CHUNK - 1)
        out += rpc(url, "eth_getLogs", [{"address": vault, "topics": [topic0], "fromBlock": hex(lo), "toBlock": hex(hi)}])
    return out


def assess(last_answer: tuple[int, int] | None, now: int, asked: set[int], answered: set[int], down_after_min: int) -> dict:
    """The verdict, from chain facts only. Pure, so it is tested without a network."""
    minutes = None if last_answer is None else max(0, (now - last_answer[1]) // 60)
    down = minutes is None or minutes >= down_after_min
    share = None if not asked else round(len(answered & asked) / len(asked), 4)
    return {
        "status": "down" if down else "answering",
        "lastCycleId": None if last_answer is None else last_answer[0],
        "lastAnsweredAt": None if last_answer is None else last_answer[1],
        "minutesSince": minutes,
        "downAfterMin": down_after_min,
        "asked24h": len(asked),
        "answered24h": len(answered & asked),
        "answeredShare24h": share,
    }


def line(status: dict, now: int) -> str:
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
    share = "n/a" if status["answeredShare24h"] is None else f"{status['answered24h']}/{status['asked24h']} ({status['answeredShare24h']:.0%})"
    if status["status"] == "down":
        since = "no proposal in the window" if status["minutesSince"] is None else f"no proposal for {status['minutesSince']} min (last: cycle {status['lastCycleId']})"
        return f"{stamp} ALERT agent not answering: {since}; answered in the last 24 h: {share}"
    return f"{stamp} ok agent answering: cycle {status['lastCycleId']} {status['minutesSince']} min ago; answered in the last 24 h: {share}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--down-after", type=int, default=45)
    parser.add_argument("--hours", type=int, default=24)
    args = parser.parse_args()
    deployment = json.loads(DEPLOYMENT.read_text())
    url, vault = deployment["rpc"], deployment["vault"]
    head = int(rpc(url, "eth_blockNumber", []), 16)
    now = int(rpc(url, "eth_getBlockByNumber", [hex(head), False])["timestamp"], 16)
    # Measured, not assumed: Base Sepolia makes a block every 0.2 s today (it was 2 s once).
    earlier = int(rpc(url, "eth_getBlockByNumber", [hex(head - 10_000), False])["timestamp"], 16)
    block_sec = max(0.05, (now - earlier) / 10_000)
    start = head - int(args.hours * 3600 / block_sec)
    posted = logs(url, vault, topic("ProposalPosted(address,uint256,uint256,uint256,uint256,uint256,uint256)"), start, head)
    requested = logs(url, vault, topic("DecisionRequested(uint256,uint256,uint256,uint256,uint256,uint256,uint256)"), start, head)
    answered = {int(entry["topics"][2], 16) for entry in posted}
    asked = {int(entry["topics"][1], 16) for entry in requested}
    last = None
    if posted:
        entry = posted[-1]
        at = int(rpc(url, "eth_getBlockByNumber", [entry["blockNumber"], False])["timestamp"], 16)
        last = (int(entry["topics"][2], 16), at)
    status = assess(last, now, asked, answered, args.down_after)
    status["checkedAt"] = now
    text = line(status, now)
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    STATUS.write_text(json.dumps(status, indent=1) + "\n")
    with LOG.open("a") as handle:
        handle.write(text + "\n")
    print(text, flush=True)
    return 1 if status["status"] == "down" else 0


if __name__ == "__main__":
    sys.exit(main())
