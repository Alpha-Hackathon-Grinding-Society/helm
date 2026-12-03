#!/usr/bin/env python3
"""The registry of scripted scenarios: every deliberate move Helm's operator made.

Helm's live run on a testnet has two kinds of movement that did not come from a market:
the operator's own price shocks (to exercise the autonomous exit) and the market-maker
swaps (to give the mock pool enough flow for the contract to measure a fee edge). Both
are real transactions and both are visible on chain. Neither is organic.

The audit's finding C9 was that the documentation presented the result of a scripted
18,000 bps price move as if it were the system's own performance. The fix is not a
disclaimer in one place; it is a registry that every generator reads, so that the claim,
the evidence table and the dashboard all carry the same label and the same transaction
hash.

The registry lives in `deployments/scenarios.json` and is written by the scripts that
apply the scenario. Each record says what was done, how much, when, which transaction
did it, and — once the chain has answered — which transaction the contract reacted with.

Usage:
    scripts/scenarios.py list
    scripts/scenarios.py add --kind price_shock --shock-bps 18000 --base-tx 0x... \\
        --base-block 12345 --note "..."
    scripts/scenarios.py link --base-tx 0x... --lasna-tx 0x... --lasna-block 6789
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATH = ROOT / "deployments" / "scenarios.json"

# What each kind of scenario means, in one line. The docs and the dashboard print this.
KIND_NOTES = {
    "price_shock": (
        "A deliberate price move applied to the mock pool by the operator. The contract "
        "reacted to it as it would react to any price move. It is not an organic market "
        "event and it is not strategy performance."
    ),
    "market_maker_swap": (
        "A scripted swap in the mock pool, made by the operator so that the pool has some "
        "flow for the contract to measure a fee edge from. The mock market is not a real "
        "market and its fees are not real fees."
    ),
    "history_replay": (
        "Real Base mainnet ETH/USDC bars replayed into the mock pool, time-compressed: the "
        "price path and each bar's fee yield are real history, the market they move is the "
        "mock pool, and the operator chose when to run it. The contract's reactions are "
        "linked by transaction. It is not organic flow and not strategy performance."
    ),
    "rejected_proposal": (
        "A well-formed proposal for a cycle that was already over, posted by the operator "
        "on purpose so the contract's rejection guard is visible on chain. It is a "
        "demonstration of the guard, not a failure of the agent."
    ),
}


def load(path: Path = DEFAULT_PATH) -> list[dict]:
    """Every scenario in the registry, oldest first. A missing file is an empty registry."""
    try:
        data = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return []
    if isinstance(data, dict):
        records = data.get("scenarios", [])
    elif isinstance(data, list):
        records = data
    else:
        records = []
    return [record for record in records if isinstance(record, dict)]


def save(records: list[dict], path: Path = DEFAULT_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "note": (
            "Every deliberate, operator-made movement in the live run. The generators of "
            "docs/EVIDENCE.md, docs/CLAIMS.md and the dashboard read this file, so a "
            "scripted scenario is labelled everywhere it appears."
        ),
        "scenarios": records,
    }
    path.write_text(json.dumps(payload, indent=2) + "\n")


def append(
    record: dict,
    path: Path = DEFAULT_PATH,
) -> dict:
    """Add a scenario to the registry and return the stored record."""
    records = load(path)
    kind = record.get("kind", "unknown")
    same_kind = [r for r in records if r.get("kind") == kind]
    record = dict(record)
    record.setdefault("id", f"{kind}-{len(same_kind) + 1}")
    record.setdefault("appliedAt", datetime.now(timezone.utc).isoformat())
    record.setdefault("note", KIND_NOTES.get(kind, "A scripted action by the operator."))
    records.append(record)
    save(records, path)
    return record


def link(
    base_tx: str,
    lasna_tx: str | None = None,
    lasna_block: int | None = None,
    path: Path = DEFAULT_PATH,
) -> dict | None:
    """Attach the chain's answer to a scenario: the transaction the contract reacted with."""
    records = load(path)
    for record in reversed(records):
        if (record.get("base") or {}).get("txHash") == base_tx:
            lasna = dict(record.get("lasna") or {})
            if lasna_tx:
                lasna["txHash"] = lasna_tx
            if lasna_block is not None:
                lasna["blockNumber"] = lasna_block
            record["lasna"] = lasna
            save(records, path)
            return record
    return None


def add_reaction(
    base_tx: str,
    cycle_id: int,
    tx_hash: str,
    chain: str,
    block_number: int | None = None,
    path: Path = DEFAULT_PATH,
) -> dict | None:
    """Link one cycle the contract decided on replayed flow to the replay that caused it.

    A replay moves the market for several cycles, so it can have several reactions; each
    one is named by its own transaction, never by a time window.
    """
    records = load(path)
    for record in reversed(records):
        if (record.get("base") or {}).get("txHash") == base_tx:
            reactions = [r for r in record.get("reactions", []) if r.get("txHash") != tx_hash]
            reactions.append(
                {"cycleId": cycle_id, "txHash": tx_hash, "chain": chain, "blockNumber": block_number}
            )
            record["reactions"] = sorted(reactions, key=lambda r: (r["cycleId"], r["chain"]))
            save(records, path)
            return record
    return None


def scenario_hashes(record: dict) -> set[str]:
    """Every transaction that identifies a scenario: its own, and the reactions linked to it."""
    hashes = set()
    for side in ("base", "lasna"):
        tx = (record.get(side) or {}).get("txHash")
        if tx:
            hashes.add(tx.lower())
    for reaction in record.get("reactions") or []:
        if reaction.get("txHash"):
            hashes.add(reaction["txHash"].lower())
    return hashes


def for_transaction(tx_hash: str | None, path: Path = DEFAULT_PATH) -> dict | None:
    """The scenario a transaction belongs to, if any."""
    if not tx_hash:
        return None
    lowered = tx_hash.lower()
    for record in load(path):
        if lowered in scenario_hashes(record):
            return record
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT_PATH)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="print the registry")

    add = sub.add_parser("add", help="record a scenario")
    add.add_argument("--kind", required=True, choices=sorted(KIND_NOTES))
    add.add_argument("--shock-bps", type=int, default=0)
    add.add_argument("--amount-usd", type=int, default=0)
    add.add_argument("--cycle-id", type=int, default=None)
    add.add_argument("--base-tx", required=True)
    add.add_argument("--base-block", type=int, default=None)
    add.add_argument("--note", default=None)

    link_parser = sub.add_parser("link", help="attach the contract's reaction to a scenario")
    link_parser.add_argument("--base-tx", required=True)
    link_parser.add_argument("--lasna-tx", default=None)
    link_parser.add_argument("--lasna-block", type=int, default=None)

    react_parser = sub.add_parser("react", help="link a cycle decided on replayed flow")
    react_parser.add_argument("--base-tx", required=True, help="the replay's first transaction")
    react_parser.add_argument("--cycle-id", type=int, required=True)
    react_parser.add_argument("--tx", required=True, help="the cycle's verdict or rebalance")
    react_parser.add_argument("--chain", choices=("lasna", "base"), required=True)
    react_parser.add_argument("--block", type=int, default=None)

    args = parser.parse_args(argv)

    if args.command == "list":
        records = load(args.file)
        if not records:
            print("no scripted scenarios recorded")
        for record in records:
            base = record.get("base") or {}
            lasna = record.get("lasna") or {}
            print(
                f"{record.get('id')}: {record.get('kind')} "
                f"shockBps={record.get('shockBps', 0)} "
                f"base={base.get('txHash', '—')}@{base.get('blockNumber', '—')} "
                f"lasna={lasna.get('txHash', '—')}@{lasna.get('blockNumber', '—')}"
            )
        return 0

    if args.command == "add":
        record = append(
            {
                "kind": args.kind,
                "shockBps": args.shock_bps,
                "amountUsd": args.amount_usd,
                "base": {"txHash": args.base_tx, "blockNumber": args.base_block},
                **({"cycleId": args.cycle_id} if args.cycle_id is not None else {}),
                **({"note": args.note} if args.note else {}),
            },
            args.file,
        )
        print(json.dumps(record, indent=2))
        return 0

    if args.command == "react":
        record = add_reaction(args.base_tx, args.cycle_id, args.tx, args.chain, args.block, args.file)
        if record is None:
            print(f"no scenario with base transaction {args.base_tx}", file=sys.stderr)
            return 1
        print(json.dumps(record, indent=2))
        return 0

    record = link(args.base_tx, args.lasna_tx, args.lasna_block, args.file)
    if record is None:
        print(f"no scenario with base transaction {args.base_tx}", file=sys.stderr)
        return 1
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
