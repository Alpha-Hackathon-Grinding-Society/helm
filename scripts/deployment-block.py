#!/usr/bin/env python3
"""Read a Foundry `forge create --json` receipt and print what the deployment record needs.

The deployment record has to name the block each contract was created in, because that
block is the only honest starting point for an evidence scan: an event collector that
starts "500 blocks ago" can silently miss the first deposit or the first cycle, and a
judge who follows the record's own range sees everything.

Usage:
    scripts/deployment-block.py --json <forge-json> [--rpc <url>]

Prints three fields, one per line:
    <deployed address>
    <creation block>
    <deployment transaction hash>

The creation block comes from the receipt Foundry prints. When the receipt is missing the
script asks the node for it with `cast receipt`, so the record never carries a guessed
block number.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def block_from_json(payload: dict) -> int | None:
    receipt = payload.get("receipt")
    if isinstance(receipt, dict):
        value = receipt.get("blockNumber")
        if value is not None:
            return int(value, 16) if isinstance(value, str) else int(value)
    value = payload.get("blockNumber")
    if value is not None:
        return int(value, 16) if isinstance(value, str) else int(value)
    return None


def block_from_node(tx_hash: str, rpc: str | None) -> int | None:
    if not rpc:
        return None
    command = ["cast", "receipt", tx_hash, "blockNumber"]
    if rpc:
        command += ["--rpc-url", rpc]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        return None
    text = completed.stdout.strip()
    if not text:
        return None
    try:
        return int(text, 16) if text.startswith("0x") else int(text)
    except ValueError:
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=Path, required=True, help="the forge create --json output")
    parser.add_argument("--rpc", default=None, help="RPC of the chain the contract landed on")
    args = parser.parse_args(argv)

    payload = json.loads(args.json.read_text())
    address = payload.get("deployedTo") or payload.get("contractAddress")
    tx_hash = payload.get("transactionHash") or ""
    if not address:
        print("forge create output has no deployed address", file=sys.stderr)
        return 1

    block = block_from_json(payload)
    if block is None:
        block = block_from_node(tx_hash, args.rpc)
    if block is None:
        print(f"could not resolve the creation block for {address}", file=sys.stderr)
        return 1

    print(address)
    print(block)
    print(tx_hash)
    return 0


if __name__ == "__main__":
    sys.exit(main())
