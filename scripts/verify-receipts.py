#!/usr/bin/env python3
"""Re-read one decisive receipt for every full cycle, straight from the chains.

`/proof.json` says the joins are structural over the committed chain record and that
`scripts/verify-deployment.sh` re-reads the receipts. This is that re-read. For every
full cycle in `agent/ledger/chain-events.jsonl` it takes the event that closed the
cycle — the vault's rebalance or no-trade, or the enforcer's refusal — fetches the
transaction receipt over JSON-RPC, and checks two things:

* the transaction succeeded (`status == 0x1`); and
* it was mined in the block the chain record says it was.

It then re-reads every transaction the /policy page links as "where each rule fired"
(`dashboard/src/lib/rules-fired.json`): status 0x1, the recorded block, and a log with
the named event's topic0 emitted by the named contract. A link on the page is therefore
a receipt the gate has confirmed, not a hash someone typed.

Exit 0 when every full cycle has a confirmed receipt and every rule link confirms. Exit 1 with the offending cycle
ids otherwise. The script reads the RPC URLs from the deployment record, so it checks
the same chains the rest of the repo names.

Usage:
    scripts/verify-receipts.py [--record agent/ledger/chain-events.jsonl]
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
RULE_LINKS = ROOT / "dashboard" / "src" / "lib" / "rules-fired.json"

# The event that closes a cycle, and the chain that emits it. The first key present on
# the row is the decisive one. A full cycle always has at least one of them; `evaluated`
# is the fallback for a cycle whose callback has not been indexed yet.
CLOSING_EVENTS = (
    ("rebalanced", "base"),
    ("noTrade", "reactive"),
    ("rejected", "reactive"),
    ("evaluated", "reactive"),
)


def rpc_call(url: str, method: str, params: list, attempts: int = 4) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    last: Exception | None = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(
                url, data=body, headers={"content-type": "application/json"}
            )
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.loads(response.read())
            if "error" in payload:
                raise RuntimeError(payload["error"])
            return payload["result"]
        except Exception as error:  # noqa: BLE001 - retry every transport failure
            last = error
            if attempt + 1 < attempts:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"{method} failed after {attempts} attempts: {last}")


def check_rule_links(rpc: dict[str, str]) -> list[str]:
    """Every transaction /policy links must be mined, at its block, with its event."""
    failures: list[str] = []
    for rule in json.loads(RULE_LINKS.read_text())["rules"]:
        for link in rule["links"]:
            label = f"rule link {rule['flag']} cycle {rule['cycleId']} ({link['event']})"
            try:
                receipt = rpc_call(rpc[link["chain"]], "eth_getTransactionReceipt", [link["txHash"]])
            except RuntimeError as error:
                failures.append(f"{label}: {error}")
                continue
            if receipt is None or receipt.get("status") != "0x1":
                failures.append(f"{label}: {link['txHash']} not mined successfully on {link['chain']}")
                continue
            if int(receipt["blockNumber"], 16) != int(link["blockNumber"]):
                failures.append(f"{label}: mined at {int(receipt['blockNumber'], 16)}, page says {link['blockNumber']}")
                continue
            emitted = any(
                log["address"].lower() == link["emitter"].lower()
                and log["topics"]
                and log["topics"][0].lower() == link["topic0"].lower()
                for log in receipt.get("logs", [])
            )
            if not emitted:
                failures.append(f"{label}: no {link['event']} log from {link['emitter']} in {link['txHash']}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", default=str(ROOT / "agent" / "ledger" / "chain-events.jsonl"))
    args = parser.parse_args()

    deployment = json.loads(DEPLOYMENT.read_text())
    rpc = {"base": deployment["rpc"], "reactive": deployment["reactive"]["rpc"]}

    rows = [
        json.loads(line)
        for line in Path(args.record).read_text().splitlines()
        if line.strip() and "_meta" not in json.loads(line)
    ]
    full = [row for row in rows if row.get("fullCycle")]

    checked = 0
    failures: list[str] = []
    for row in full:
        cycle_id = row["cycleId"]
        event = next(((row[key], chain) for key, chain in CLOSING_EVENTS if row.get(key)), None)
        if event is None:
            failures.append(f"cycle {cycle_id}: no closing event in the record")
            continue
        detail, chain = event
        tx_hash = detail.get("txHash")
        recorded_block = detail.get("blockNumber")
        if not tx_hash or recorded_block is None:
            failures.append(f"cycle {cycle_id}: closing event has no transaction or block")
            continue
        try:
            receipt = rpc_call(rpc[chain], "eth_getTransactionReceipt", [tx_hash])
        except RuntimeError as error:
            failures.append(f"cycle {cycle_id}: {error}")
            continue
        if receipt is None:
            failures.append(f"cycle {cycle_id}: {tx_hash} is not mined on {chain}")
            continue
        status = receipt.get("status")
        block = int(receipt.get("blockNumber", "0x0"), 16)
        if status != "0x1":
            failures.append(f"cycle {cycle_id}: {tx_hash} status {status} on {chain}")
            continue
        if block != int(recorded_block):
            failures.append(
                f"cycle {cycle_id}: {tx_hash} mined at block {block}, record says {recorded_block}"
            )
            continue
        checked += 1

    rule_failures = check_rule_links(rpc)
    links = sum(len(rule["links"]) for rule in json.loads(RULE_LINKS.read_text())["rules"])
    failures.extend(rule_failures)

    if failures:
        print(f"{checked}/{len(full)} decisive receipts confirmed", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
        return 1
    print(
        f"{checked}/{len(full)} full cycles: decisive receipt confirmed, status 0x1, block matches; "
        f"{links}/{links} rule links on /policy confirmed with their event"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
