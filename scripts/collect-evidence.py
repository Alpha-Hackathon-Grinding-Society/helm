#!/usr/bin/env python3
"""Collect the on-chain evidence of Helm's loop and write it down.

The README and the submission need a table of cycles, and every row of that table has to
be a transaction that a judge can open in a block explorer and read. This script builds it
from the two chains themselves:

  * **Reactive Lasna** (5318007) holds the enforcer. Its events say when a cycle opened,
    what the model proposed, what the contract allowed, and whether the contract pulled the
    position out on its own.
  * **Base Sepolia** (84532) holds the vault. Its events say when the vault was asked, when
    the agent posted, and whether funds actually moved.

The two chains are joined by `cycleId`, which is the same number in both: the enforcer
opens the cycle, the vault is asked about that cycle, and the vault is told what to do with
that cycle. Every row therefore carries up to five transaction hashes across two chains.

Nothing here is typed by hand. The script reads the chains, writes the JSON, and writes
the markdown from the same data, so the two can never disagree.

Usage:
    scripts/collect-evidence.py [--deployment deployments/base-sepolia.json]
                                [--out agent/ledger/chain-events.jsonl]
                                [--markdown docs/EVIDENCE.md]
                                [--lasna-blocks 60000]
                                [--base-blocks 250000]

The two lookbacks are different because the two chains have different block times: Lasna
blocks are a second apart, Base Sepolia's are about two hundred milliseconds apart, so the
same window of wall-clock time is a lot more blocks on the second chain.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agent"))
sys.path.insert(0, str(ROOT / "scripts"))

from scenarios import KIND_NOTES, load as load_scenarios, scenario_hashes  # noqa: E402

from helm_agent.chain import (  # noqa: E402
    AUTONOMOUS_EXIT_TOPIC,
    CYCLE_EXPIRED_TOPIC,
    CYCLE_OPENED_TOPIC,
    ChainClient,
    DECISION_REQUESTED_TOPIC,
    DEPOSITED_TOPIC,
    FORECAST_GRADED_TOPIC,
    NO_TRADE_TOPIC,
    POSITION_SYNCED_TOPIC,
    PROPOSAL_CLAMPED_TOPIC,
    PROPOSAL_EVALUATED_TOPIC,
    PROPOSAL_POSTED_TOPIC,
    PROPOSAL_REJECTED_TOPIC,
    REBALANCE_REQUESTED_TOPIC,
    REBALANCED_TOPIC,
    decode_address_at,
    decode_uints,
)

# The clamp bits, in the order `HelmTypes.sol` defines them.
CLAMP_NAMES = [
    (1 << 0, "LP_ABOVE_MAX"),
    (1 << 1, "LP_BELOW_MIN"),
    (1 << 2, "RANGE_ABOVE_MAX"),
    (1 << 3, "RANGE_BELOW_MIN"),
    (1 << 4, "VOLATILITY_EXIT"),
    (1 << 5, "ECONOMIC_VETO"),
    (1 << 6, "NO_TRADE"),
]

# The reject flags, in the order `HelmReject` defines them.
REJECT_NAMES = [
    (1 << 0, "UNKNOWN_AGENT"),
    (1 << 1, "CYCLE_MISMATCH"),
    (1 << 2, "STALE"),
    (1 << 3, "NO_LIMITS"),
    (1 << 4, "PAUSED"),
    (1 << 5, "REPLAY"),
    (1 << 6, "BAD_INPUT"),
]


def decode_flags(value: int, names: list[tuple[int, str]]) -> list[str]:
    """The names of every flag set in `value`."""
    return [name for bit, name in names if value & bit]


def load_deployment(path: Path) -> dict:
    return json.loads(path.read_text())


def collect(client: ChainClient, address: str, topics: list[str], from_block: int, to_block: int):
    """Every log of a contract for a set of topics, as raw log objects.

    The filter is one position holding several alternatives, so it reads as "topic 0 is any
    of these". A list of one-element lists would be read as "topic 0 is the first *and*
    topic 1 is the second", which matches nothing.
    """
    return client.get_logs(address, [topics], from_block, to_block)


# Every place a cycle can carry a transaction hash. A scripted scenario is attached to the
# cycle whose transaction is the one the scenario recorded, on either chain.
TX_KEYS = (
    "opened",
    "requested",
    "posted",
    "extraPosted",
    "evaluated",
    "clamped",
    "rejected",
    "noTrade",
    "rebalanced",
    "autonomousExit",
    "expired",
    "positionSynced",
)


def scenario_for_record(record: dict, scenarios: list[dict]) -> dict | None:
    """The scripted scenario a cycle belongs to, if any.

    The match is by transaction hash, never by time or by guesswork: a cycle is labelled
    only when one of its own transactions is the transaction the scenario recorded. That is
    what makes the label checkable — a reader can open the transaction and see the same
    hash in the registry.
    """
    hashes = set()
    for key in TX_KEYS:
        value = record.get(key)
        if isinstance(value, list):
            for item in value:
                tx = (item or {}).get("txHash")
                if tx:
                    hashes.add(tx.lower())
            continue
        tx = (value or {}).get("txHash")
        if tx:
            hashes.add(tx.lower())
    if not hashes:
        return None
    for scenario in scenarios:
        if scenario_hashes(scenario) & hashes:
            return {
                "id": scenario.get("id"),
                "kind": scenario.get("kind"),
                "shockBps": scenario.get("shockBps", 0),
                "amountUsd": scenario.get("amountUsd", 0),
                "cycleId": scenario.get("cycleId"),
                "note": scenario.get("note"),
                "base": scenario.get("base"),
                "lasna": scenario.get("lasna"),
            }
    return None


def build_cycles(
    deployment: dict,
    lasna: ChainClient,
    base: ChainClient,
    lasna_blocks: int | None = None,
    base_blocks: int | None = None,
) -> tuple[list[dict], dict]:
    """Read both chains and join their events into one record per cycle.

    The window defaults to the deployment itself: `lasna_blocks`/`base_blocks` of `None`
    means "start where the contract was created". A fixed lookback of a few hundred
    thousand blocks silently misses the deposit, the first cycles and the autonomous exit
    whenever the chain has moved on since the deployment, and the evidence file then
    describes a run that never happened.

    Returns the records and the range they were read from, so the output can carry the
    block range it was collected over.
    """
    reactive_address = deployment["reactive"]["address"]
    vault_address = deployment["vault"]

    scenarios = load_scenarios()

    lasna_head = lasna.block_number()
    base_head = base.block_number()

    lasna_deployment = deployment["reactive"].get("deploymentBlock")
    base_deployment = deployment.get("deploymentBlock")
    if lasna_blocks is None:
        if lasna_deployment is None:
            raise SystemExit(
                "the deployment record does not name reactive.deploymentBlock, so the "
                "collector cannot tell where the run started. Pass --lasna-blocks to "
                "choose the window yourself."
            )
        lasna_from = lasna_deployment
    else:
        lasna_from = max(0, lasna_head - lasna_blocks)
    if base_blocks is None:
        if base_deployment is None:
            raise SystemExit(
                "the deployment record does not name deploymentBlock, so the collector "
                "cannot tell where the run started. Pass --base-blocks to choose the "
                "window yourself."
            )
        base_from = base_deployment
    else:
        base_from = max(0, base_head - base_blocks)

    lasna_logs = collect(
        lasna,
        reactive_address,
        [
            CYCLE_OPENED_TOPIC,
            CYCLE_EXPIRED_TOPIC,
            PROPOSAL_EVALUATED_TOPIC,
            PROPOSAL_CLAMPED_TOPIC,
            PROPOSAL_REJECTED_TOPIC,
            NO_TRADE_TOPIC,
            REBALANCE_REQUESTED_TOPIC,
            AUTONOMOUS_EXIT_TOPIC,
            FORECAST_GRADED_TOPIC,
        ],
        lasna_from,
        lasna_head,
    )
    base_logs = collect(
        base,
        vault_address,
        [
            DECISION_REQUESTED_TOPIC,
            PROPOSAL_POSTED_TOPIC,
            REBALANCED_TOPIC,
            DEPOSITED_TOPIC,
            POSITION_SYNCED_TOPIC,
        ],
        base_from,
        base_head,
    )

    # The first deposit and the first cycle are the two events that say the run really
    # started. If the window does not hold them, the evidence is a fragment and the
    # collector refuses to write it.
    if not any(log.topics[0] == DEPOSITED_TOPIC for log in base_logs):
        raise SystemExit(
            f"no Deposited event between Base block {base_from} and {base_head}: the "
            "window does not cover the deployment, so the evidence would start in the "
            "middle of the run. Check deploymentBlock in the deployment record."
        )
    if not any(log.topics[0] == CYCLE_OPENED_TOPIC for log in lasna_logs):
        raise SystemExit(
            f"no CycleOpened event between Lasna block {lasna_from} and {lasna_head}: the "
            "window does not cover the deployment, so the evidence would start in the "
            "middle of the run. Check reactive.deploymentBlock in the deployment record."
        )

    cycles: dict[int, dict] = {}
    deposits: list[dict] = []
    owner_position_syncs: list[dict] = []

    def slot(cycle_id: int) -> dict:
        return cycles.setdefault(
            cycle_id,
            {
                "cycleId": cycle_id,
                "opened": None,
                "expired": None,
                "requested": None,
                "posted": None,
                "extraPosted": [],
                "evaluated": None,
                "rejected": None,
                "noTrade": None,
                "rebalanceRequested": None,
                "rebalanced": None,
                "forecastGraded": None,
                "autonomousExit": None,
            },
        )

    for log in lasna_logs:
        topic = log.topics[0]
        cycle_id = int(log.topics[1], 16)
        record = slot(cycle_id)
        if topic == CYCLE_OPENED_TOPIC:
            values = decode_uints(log.data, 4)
            record["opened"] = {
                "priceE18": values[0],
                "rateBps": values[1],
                "volBps": values[2],
                "openedAt": values[3],
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }
        elif topic == CYCLE_EXPIRED_TOPIC:
            record["expired"] = {
                "waitedSec": decode_uints(log.data, 1)[0],
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }
        elif topic == PROPOSAL_EVALUATED_TOPIC:
            values = decode_uints(log.data, 6)
            record["evaluated"] = {
                "modelLpShareBps": values[0],
                "finalLpShareBps": values[1],
                "modelRangeWidthBps": values[2],
                "finalRangeWidthBps": values[3],
                "clampMask": values[4],
                "clampNames": decode_flags(values[4], CLAMP_NAMES),
                "evaluatedAt": values[5],
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
                "topic": log.topics[0],
            }
        elif topic == PROPOSAL_CLAMPED_TOPIC:
            values = decode_uints(log.data, 3)
            record["clamped"] = {
                "modelLpShareBps": values[0],
                "finalLpShareBps": values[1],
                "clampMask": values[2],
                "clampNames": decode_flags(values[2], CLAMP_NAMES),
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
                "topic": log.topics[0],
            }
        elif topic == PROPOSAL_REJECTED_TOPIC:
            reason = decode_uints(log.data, 1)[0]
            record["rejected"] = {
                "reason": reason,
                "reasonNames": decode_flags(reason, REJECT_NAMES) or [f"UNKNOWN_{reason}"],
                "proposer": decode_address_at(log.data, 1),
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
                "topic": log.topics[0],
            }
        elif topic == NO_TRADE_TOPIC:
            values = decode_uints(log.data, 3)
            record["noTrade"] = {
                "currentLpShareBps": values[0],
                "targetLpShareBps": values[1],
                "clampMask": values[2],
                "clampNames": decode_flags(values[2], CLAMP_NAMES),
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }
        elif topic == REBALANCE_REQUESTED_TOPIC:
            values = decode_uints(log.data, 5)
            record["rebalanceRequested"] = {
                "lpShareBps": values[0],
                "rangeWidthBps": values[1],
                "action": values[2],
                "clampMask": values[3],
                "requestedAt": values[4],
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }
        elif topic == AUTONOMOUS_EXIT_TOPIC:
            values = decode_uints(log.data, 3)
            record["autonomousExit"] = {
                "volBps": values[0],
                "rangeWidthBps": values[1],
                "exitedAt": values[2],
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }
        elif topic == FORECAST_GRADED_TOPIC:
            values = decode_uints(log.data, 4)
            record["forecastGraded"] = {
                "volErrBps": values[0],
                "rateErrBps": values[1],
                "realizedVolBps": values[2],
                "realizedRateBps": values[3],
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }

    for log in base_logs:
        topic = log.topics[0]
        if topic == DEPOSITED_TOPIC:
            values = decode_uints(log.data, 2)
            deposits.append(
                {
                    "owner": "0x" + log.topics[1][-40:],
                    "amount": values[0],
                    "totalValueUsd": values[1],
                    "blockNumber": log.block_number,
                    "txHash": log.transaction_hash,
                }
            )
        elif topic == POSITION_SYNCED_TOPIC:
            cycle_id = int(log.topics[1], 16)
            values = decode_uints(log.data, 4)
            sync = {
                "lpShareBps": values[0],
                "rangeWidthBps": values[1],
                "lpValueUsd": values[2],
                "totalValueUsd": values[3],
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }
            # Cycle 0 is the owner's own funding and withdrawal, not a decision cycle. It
            # belongs with the deposits, not in the cycle table.
            if cycle_id == 0:
                owner_position_syncs.append(sync)
            else:
                slot(cycle_id)["positionSynced"] = sync
        elif topic == DECISION_REQUESTED_TOPIC:
            cycle_id = int(log.topics[1], 16)
            values = decode_uints(log.data, 6)
            slot(cycle_id)["requested"] = {
                "priceE18": values[0],
                "rateBps": values[1],
                "volBps": values[2],
                "currentLpShareBps": values[3],
                "totalValueUsd": values[4],
                "requestedAt": values[5],
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }
        elif topic == PROPOSAL_POSTED_TOPIC:
            cycle_id = int(log.topics[2], 16)
            values = decode_uints(log.data, 5)
            record_posted(
                slot(cycle_id),
                {
                    "proposer": "0x" + log.topics[1][-40:],
                    "lpShareBps": values[0],
                    "rangeWidthBps": values[1],
                    "forecastVolBps": values[2],
                    "forecastYieldBps": values[3],
                    "proposedAt": values[4],
                    "blockNumber": log.block_number,
                    "txHash": log.transaction_hash,
                },
            )
        elif topic == REBALANCED_TOPIC:
            cycle_id = int(log.topics[1], 16)
            values = decode_uints(log.data, 6)
            slot(cycle_id)["rebalanced"] = {
                "lpShareBps": values[0],
                "rangeWidthBps": values[1],
                "lpValueUsd": values[2],
                "totalValueUsd": values[3],
                "action": values[4],
                "clampMask": values[5],
                "clampNames": decode_flags(values[5], CLAMP_NAMES),
                "blockNumber": log.block_number,
                "txHash": log.transaction_hash,
            }

    ordered = [cycles[key] for key in sorted(cycles)]
    # The vault's `Rebalanced` event carries no timestamp, so the block it landed in is the
    # only honest way to say when the money actually moved.
    for record in ordered:
        if record["rebalanced"]:
            record["rebalanced"]["timestamp"] = block_timestamp(base, record["rebalanced"]["blockNumber"])
    for record in ordered:
        record["outcome"] = outcome_of(record)
        record["fullCycle"] = is_full_cycle(record)
        record["scenario"] = scenario_for_record(record, scenarios)

    meta = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "base": {"rpc": base.rpc_url, "fromBlock": base_from, "toBlock": base_head},
        "lasna": {"rpc": lasna.rpc_url, "fromBlock": lasna_from, "toBlock": lasna_head},
        "deploymentBlock": base_deployment,
        "reactiveDeploymentBlock": lasna_deployment,
        "deposits": deposits,
        "ownerPositionSyncs": owner_position_syncs,
        "scenarios": scenarios,
    }
    return ordered, meta


def record_posted(record: dict, entry: dict) -> None:
    """Keep the cycle's proposal, and keep any later one beside it.

    A cycle can receive more than one proposal: the operator posts a deliberately
    stale one to show the refusal guard, and that proposal arrives after the agent's
    own answer. Overwriting `posted` with it made the evidence say the agent posted
    the scripted proposal, which is false. The first proposal stays the cycle's
    proposal; the rest are kept in `extraPosted`, where the tables can show them.
    """
    if record.get("posted") is None:
        record["posted"] = entry
    else:
        record.setdefault("extraPosted", []).append(entry)


def outcome_of(record: dict) -> str:
    """What the chain did with this cycle, in one word."""
    if record["rebalanced"]:
        action = record["rebalanced"]["action"]
        return "autonomous_exit" if action == 1 else "rebalanced"
    if record["rebalanceRequested"]:
        return "rebalance_requested"
    if record["noTrade"]:
        return "no_trade"
    if record["rejected"]:
        # A refusal after the cycle has already ended is a property of the later
        # proposal, not of the cycle, so the cycle keeps the outcome it had.
        return "rejected"
    if record["evaluated"]:
        return "evaluated"
    if record["expired"]:
        return "expired"
    return "open"


def is_full_cycle(record: dict) -> bool:
    """Whether the cycle went all the way round.

    A full cycle is: the contract opened it, the vault was asked about it, the agent
    posted a proposal, the contract judged that proposal, and the cycle ended in a
    decision — a rebalance, a no-trade, or a rejection. A cycle that only opened, or that
    expired unanswered, is not a full cycle and is not counted as one.
    """
    return bool(
        record["opened"]
        and record["requested"]
        and record["posted"]
        and (record["evaluated"] or record["rejected"])
        and (record["rebalanced"] or record["noTrade"] or record["rejected"])
    )


def short(hash_value: str | None) -> str:
    if not hash_value:
        return "—"
    return f"`{hash_value[:10]}…{hash_value[-6:]}`"


def link(hash_value: str | None, base_url: str) -> str:
    if not hash_value:
        return "—"
    return f"[`{hash_value[:8]}…`]({base_url}{hash_value})"


def block_timestamp(client: ChainClient, block_number: int) -> int | None:
    """The timestamp of a block, or `None` if the node will not say."""
    try:
        return client.block_timestamp(block_number)
    except Exception:
        return None


def write_jsonl(records: list[dict], path: Path, meta: dict | None = None) -> None:
    """Write the records, with the collection range as a header line.

    The header is the first line of the file and carries the block range and the RPCs the
    evidence was read from. A reader that skips rows with a `_meta` key sees only cycles;
    a reader that wants the range has it without a second file to keep in step.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as handle:
        if meta:
            handle.write(json.dumps({"_meta": meta}, sort_keys=True) + "\n")
        for record in records:
            handle.write(json.dumps(record, sort_keys=True) + "\n")


def segment_runs(runs: list[list[dict]], windows: list[dict]) -> list[tuple[list[dict], dict | None]]:
    """Split each run of expired cycles by the recorded outage window each cycle falls in.

    One run can have more than one cause (the laptop slept, then the first cycles after it
    woke were missed for a reason the record does not show), so a run is cut wherever the
    covering window changes; cycles no window covers form undiagnosed segments.
    """

    def window_of(cycle_id: int) -> dict | None:
        for window in windows:
            if window.get("from", 0) <= cycle_id <= window.get("to", -1):
                return window
        return None

    segments: list[tuple[list[dict], dict | None]] = []
    for run in runs:
        current: tuple[list[dict], dict | None] | None = None
        for row in run:
            window = window_of(row["cycleId"])
            if current is not None and current[1] is window:
                current[0].append(row)
            else:
                current = ([row], window)
                segments.append(current)
    return segments


def write_markdown(records: list[dict], deployment: dict, path: Path, meta: dict | None = None) -> None:
    lasna_url = deployment["reactive"]["explorer"].rstrip("/") + "/tx/"
    base_url = deployment["explorer"].rstrip("/") + "/tx/"
    # The scenarios are the ones this collection read, carried in the header, so the
    # document and the machine-readable file describe the same set of operator moves.
    scenarios = (meta or {}).get("scenarios")
    if scenarios is None:
        scenarios = load_scenarios()

    full = [r for r in records if r["fullCycle"]]
    clamped = [r for r in records if r["evaluated"] and r["evaluated"]["clampMask"]]
    vetoed = [r for r in records if r["evaluated"] and r["evaluated"]["clampMask"] & (1 << 5)]
    rejected = [r for r in records if r["rejected"]]
    exits = [r for r in records if r["autonomousExit"] or (r["rebalanced"] and r["rebalanced"]["action"] == 1)]
    rebalanced = [r for r in records if r["rebalanced"]]
    opened_lp = [r for r in rebalanced if r["rebalanced"]["lpShareBps"] > 0]
    no_trade = [r for r in records if r["noTrade"]]
    expired = [r for r in records if r["expired"] and not r["posted"]]

    # The longest run of consecutive cycle ids that were written off unanswered. This is the
    # window where no agent was running; it is reported rather than trimmed.
    runs: list[list[dict]] = []
    current: list[dict] = []
    for record in expired:
        if current and record["cycleId"] != current[-1]["cycleId"] + 1:
            runs.append(current)
            current = []
        current.append(record)
    if current:
        runs.append(current)
    gap = max(runs, key=len) if runs else []

    def opened_utc(record: dict) -> str:
        ts = (record.get("opened") or {}).get("openedAt")
        if not ts:
            return "unknown time"
        return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines: list[str] = []
    add = lines.append

    add("# On-chain evidence")
    add("")
    add(
        "Every row below was read off the two chains by `scripts/collect-evidence.py`, which "
        "writes this file and `agent/ledger/chain-events.jsonl` from the same pass. Nothing "
        "here is typed by hand."
    )
    add("")
    add(f"* **Enforcer (Reactive Lasna, {deployment['reactive']['chainId']})** — `{deployment['reactive']['address']}`")
    add(f"* **Vault (Base Sepolia, {deployment['chainId']})** — `{deployment['vault']}`")
    if meta:
        add(
            f"* **Collected:** {meta['generatedAt']} · Base blocks "
            f"{meta['base']['fromBlock']}–{meta['base']['toBlock']} · Lasna blocks "
            f"{meta['lasna']['fromBlock']}–{meta['lasna']['toBlock']}"
        )
        add(f"* **RPC:** Base `{meta['base']['rpc']}` · Lasna `{meta['lasna']['rpc']}`")
    add(f"* **Cycles seen:** {len(records)} · **full cycles:** {len(full)}")
    add(f"* **Proposals clamped by the contract:** {len(clamped)}")
    add(f"* **Proposals stopped by the economic veto:** {len(vetoed)}")
    add(f"* **Proposals rejected before execution:** {len(rejected)}")
    add(f"* **Rebalances that moved funds:** {len(rebalanced)} (of which {len(opened_lp)} opened a liquidity position)")
    add(f"* **Autonomous exits (contract acted without the model):** {len(exits)}")
    add(f"* **No-trades (move below the minimum trade):** {len(no_trade)}")
    add(f"* **Cycles written off unanswered:** {len(expired)}")
    if scenarios:
        add(
            f"* **Scripted scenarios recorded:** {len(scenarios)} — operator-made moves, "
            "listed in the section below. None of them is organic market data."
        )
    if gap:
        add(
            f"* **The longest unanswered run:** {len(gap)} cycles, "
            f"{gap[0]['cycleId']}–{gap[-1]['cycleId']}, from {opened_utc(gap[0])} to {opened_utc(gap[-1])}"
        )
    add("")
    if runs:
        # The cause of each window is read from `deployments/outages.json`, not written
        # into this function. A diagnosis typed into the generator is a claim nobody can
        # check; one that names its window can be compared with the agent's log.
        outages = {}
        try:
            outages = json.loads((ROOT / "deployments" / "outages.json").read_text())
        except (OSError, json.JSONDecodeError):
            outages = {}
        windows = outages.get("windows", [])

        segments = segment_runs(runs, windows)

        add("Why each window expired, in the operator's own record (`deployments/outages.json`):")
        add("")
        add("| Cycles | Window | When | Cause | Fixed in |")
        add("| --- | --- | --- | --- | --- |")
        for segment, window in segments:
            span = f"{segment[0]['cycleId']}" if len(segment) == 1 else f"{segment[0]['cycleId']}–{segment[-1]['cycleId']}"
            when = f"{opened_utc(segment[0])[5:]} → {opened_utc(segment[-1])[5:]}"
            cause = window["cause"] if window else "undiagnosed"
            fixed = f"`{window['fixedIn']}`" if window and window.get("fixedIn") else "—"
            add(f"| {len(segment)} | {span} | {when} | {cause} | {fixed} |")
        add("")
        undiagnosed = [segment for segment, window in segments if window is None]
        if undiagnosed:
            add(
                f"{len(undiagnosed)} window(s) have no recorded cause. They are listed as "
                "undiagnosed rather than guessed."
            )
            add("")
        for segment, window in segments:
            if window:
                add(f"- **Cycles {segment[0]['cycleId']}–{segment[-1]['cycleId']}:** {window['detail']}")
        add("")
        add(
            "The expiry itself is the designed failure mode: the enforcer keeps opening cycles on "
            "its cron subscription and writes each one off when the freshness window closes, with "
            "no proposal and no callback that moves funds. The model is an input, not a dependency. "
            "The runs are left in the record rather than trimmed."
        )
        add("")

    add("## Scripted scenarios")
    add("")
    if not scenarios:
        add(
            "No scripted scenarios are recorded for this deployment. Every move below is "
            "either organic to the mock market or the agent's own decision."
        )
    else:
        add(
            "A testnet has no organic market. The operator made the moves below on purpose, "
            "and they are listed here so that no reader mistakes them for market data or for "
            "strategy performance. Each one is a real transaction; the link is the check."
        )
        add("")
        add("| # | What | Size | Base transaction | Contract's reaction | Why it was made |")
        add("| --- | --- | --- | --- | --- | --- |")
        for scenario in scenarios:
            kind = scenario.get("kind", "unknown")
            size = "—"
            if kind == "price_shock":
                size = f"{int(scenario.get('shockBps', 0)):,} bps"
            elif kind == "market_maker_swap":
                size = f"${int(scenario.get('amountUsd', 0)):,}"
            elif kind == "rejected_proposal":
                size = f"cycle {scenario.get('cycleId', '—')}"
            base = scenario.get("base") or {}
            lasna = scenario.get("lasna") or {}
            add(
                f"| {scenario.get('id', '—')} "
                f"| {kind.replace('_', ' ')} "
                f"| {size} "
                f"| {link(base.get('txHash'), base_url)} "
                f"| {link(lasna.get('txHash'), lasna_url)} "
                f"| {KIND_NOTES.get(kind, 'A scripted action by the operator.')} |"
            )
        add("")
        if any(s.get("kind") == "price_shock" for s in scenarios):
            add(
                "**The price shock is not a return.** It is a deliberate move applied to a mock "
                "pool. The contract's reaction to it — the autonomous exit — is real and is the "
                "thing being demonstrated. The price move itself is not market data, and no "
                "performance number in this repository is computed from it."
            )
            add("")
        if any(s.get("kind") == "market_maker_swap" for s in scenarios):
            add(
                "**The market-maker swaps are not organic flow.** The mock pool has no traders, "
                "so the operator supplies the flow the contract measures its fee edge from. The "
                "fees are real on chain and the contract's decision to leave lending is real, "
                "but the flow that produced them was scripted. The backtest is the source of "
                "truth for what the strategy would earn on real flow."
            )
            add("")

    add("## The loop, leg by leg")
    add("")
    add(
        "A full cycle has six legs. The first three are the Reactive part: the contract opens "
        "the cycle on Lasna, calls back to the vault on Base Sepolia, and the agent answers by "
        "posting a proposal. The last three are the enforcement part: the contract judges the "
        "proposal against the envelope, and either moves the position or refuses to."
    )
    add("")
    add(
        "| Cycle | Opened (Lasna) | Asked (Base) | Posted (Base) | Judged (Lasna) | "
        "Refused (Lasna) | Result | Model → enforced | Clamp |"
    )
    add("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for record in records:
        if not record["fullCycle"]:
            continue
        opened = record["opened"]
        requested = record["requested"]
        posted = record["posted"]
        judged = record["evaluated"] or record["rejected"]
        evaluated = record["evaluated"]
        if evaluated:
            model = evaluated["modelLpShareBps"]
            enforced = evaluated["finalLpShareBps"]
            clamp = ", ".join(evaluated["clampNames"]) or "none"
        else:
            model = posted["lpShareBps"] if posted else "—"
            enforced = "—"
            clamp = ", ".join(record["rejected"]["reasonNames"])
        refused = record.get("rejected")
        add(
            f"| {record['cycleId']} "
            f"| {link(opened['txHash'], lasna_url)} "
            f"| {link(requested['txHash'], base_url)} "
            f"| {link(posted['txHash'], base_url)} "
            f"| {link(judged['txHash'], lasna_url)} "
            f"| {link(refused['txHash'], lasna_url) if refused else '—'} "
            f"| {record['outcome']} "
            f"| {model} → {enforced} bps "
            f"| {clamp} |"
        )
    add("")

    add("## Every cycle, including the ones that did not complete")
    add("")
    add("| Cycle | Outcome | Opened | Asked | Posted | Judged | Result tx |")
    add("| --- | --- | --- | --- | --- | --- | --- |")
    for record in records:
        opened = record["opened"]
        requested = record["requested"]
        posted = record["posted"]
        judged = record["evaluated"] or record["rejected"]
        # Every result the chain produced for this cycle, not just the first one found.
        # A cycle can end in a no-trade and then have a later proposal refused, and
        # showing only one of the two hides half of what happened.
        results = []
        for key, url in (
            ("rebalanced", base_url),
            ("noTrade", lasna_url),
            ("rejected", lasna_url),
            ("expired", lasna_url),
            ("autonomousExit", lasna_url),
        ):
            value = record.get(key)
            if value and value.get("txHash"):
                results.append(link(value["txHash"], url))
        result_cell = " · ".join(results) if results else "—"
        add(
            f"| {record['cycleId']} "
            f"| {record['outcome']} "
            f"| {link(opened['txHash'] if opened else None, lasna_url)} "
            f"| {link(requested['txHash'] if requested else None, base_url)} "
            f"| {link(posted['txHash'] if posted else None, base_url)} "
            f"| {link(judged['txHash'] if judged else None, lasna_url)} "
            f"| {result_cell} |"
        )
    add("")

    add("## The five things the judges are asked to look for")
    add("")
    if clamped:
        # Prefer a clamp that still let funds move, so the example is the envelope at work
        # rather than a cycle that the economic veto also zeroed.
        record = next((r for r in clamped if r["evaluated"]["finalLpShareBps"] > 0), clamped[0])
        add(
            f"1. **A clamped proposal.** Cycle {record['cycleId']}: the model asked for "
            f"{record['evaluated']['modelLpShareBps']} bps, the contract allowed "
            f"{record['evaluated']['finalLpShareBps']} bps. "
            f"Clamp bits: {', '.join(record['evaluated']['clampNames'])}. "
            f"Transaction: {link(record['evaluated']['txHash'], lasna_url)}"
        )
    else:
        add("1. **A clamped proposal.** Not observed.")
    if vetoed:
        record = vetoed[0]
        add(
            f"2. **The economic veto.** Cycle {record['cycleId']}: the fee edge did not clear the "
            f"contract's margin (an edge it has not yet measured counts as none), so it sent the "
            f"allocation to zero on its own. The vetoes made on a measured edge are tabulated in "
            f"the README, section \"The measured veto, on chain\". "
            f"Clamp bits: {', '.join(record['evaluated']['clampNames'])}. "
            f"Transaction: {link(record['evaluated']['txHash'], lasna_url)}"
        )
    else:
        add("2. **The economic veto.** Not observed.")
    if rebalanced:
        record = rebalanced[0]
        value = record["rebalanced"]["lpValueUsd"] / 10**18
        add(
            f"3. **Funds actually moving.** Cycle {record['cycleId']}: the vault took a "
            f"{record['rebalanced']['lpShareBps']} bps liquidity position worth "
            f"${value:,.2f} out of a ${record['rebalanced']['totalValueUsd'] / 10**18:,.2f} "
            f"vault. Transaction: {link(record['rebalanced']['txHash'], base_url)}"
        )
        scripted_swaps = [
            s
            for s in scenarios
            if s.get("kind") == "market_maker_swap"
            and int((s.get("base") or {}).get("blockNumber") or 0) < record["rebalanced"]["blockNumber"]
        ]
        if scripted_swaps:
            add(
                "   The fee edge this cycle acted on was measured from the scripted "
                "market-maker swaps listed above, not from organic flow."
            )
    else:
        add("3. **Funds actually moving.** Not observed.")
    if exits:
        record = exits[0]
        source = record["autonomousExit"] or record["rebalanced"]
        add(
            f"4. **The contract acting without the model.** Cycle {record['cycleId']}: "
            f"the contract measured {source.get('volBps', '—')} bps of volatility, over the "
            f"user's exit level, and pulled the position to zero with no proposal in sight. "
            f"Transaction: {link(source['txHash'], lasna_url if record['autonomousExit'] else base_url)}"
        )
        scenario = record.get("scenario")
        if scenario and scenario.get("kind") == "price_shock":
            add(
                f"   The volatility that triggered this exit came from the scripted "
                f"{int(scenario.get('shockBps', 0)):,} bps price move: "
                f"{link((scenario.get('base') or {}).get('txHash'), base_url)}. "
                "The contract's decision is real; the market move is not."
            )
    else:
        add("4. **The contract acting without the model.** Not observed in this window.")
    if rejected:
        record = rejected[0]
        add(
            f"5. **A proposal refused before execution.** Cycle {record['cycleId']}: refused with "
            f"{', '.join(record['rejected']['reasonNames'])}. The agent's proposal carries no "
            f"authority: the contract checked it and threw it away. "
            f"Transaction: {link(record['rejected']['txHash'], lasna_url)}"
        )
    else:
        add("5. **A proposal refused before execution.** Not observed in this window.")
    add("")

    add("## Latency across the whole loop")
    add("")
    add(
        "The event announcement asks for latency measured across the full loop, not one leg "
        "of it. The numbers below are the gap between the block the contract opened the cycle "
        "in and the block the vault's rebalance landed in, and the gap between opening the "
        "cycle and the agent's proposal."
    )
    add("")
    add("| Cycle | Open → proposal | Open → enforced | Open → funds moved |")
    add("| --- | --- | --- | --- |")
    latencies = []
    for record in records:
        if not record["fullCycle"] or not record["opened"]:
            continue
        opened = record["opened"]
        proposal_seconds = None
        if record["posted"] and record["posted"]["proposedAt"] and opened["openedAt"]:
            proposal_seconds = record["posted"]["proposedAt"] - opened["openedAt"]
        judged_seconds = None
        if record["evaluated"] and record["evaluated"]["evaluatedAt"] and opened["openedAt"]:
            judged_seconds = record["evaluated"]["evaluatedAt"] - opened["openedAt"]
        moved_seconds = None
        if record["rebalanced"] and record["rebalanced"].get("timestamp") and opened["openedAt"]:
            moved_seconds = record["rebalanced"]["timestamp"] - opened["openedAt"]
        if proposal_seconds is None and judged_seconds is None:
            continue
        latencies.append((proposal_seconds, judged_seconds))
        add(
            f"| {record['cycleId']} "
            f"| {f'{proposal_seconds:.0f}s' if proposal_seconds is not None else '—'} "
            f"| {f'{judged_seconds:.0f}s' if judged_seconds is not None else '—'} "
            f"| {f'{moved_seconds:.0f}s' if moved_seconds is not None else '—'} |"
        )
    add("")
    if latencies:
        proposals = [p for p, _ in latencies if p is not None]
        judged = [j for _, j in latencies if j is not None]
        if proposals:
            add(
                f"* Open → proposal: median **{sorted(proposals)[len(proposals) // 2]:.0f}s**, "
                f"worst **{max(proposals):.0f}s** over {len(proposals)} cycles."
            )
        if judged:
            add(
                f"* Open → enforced: median **{sorted(judged)[len(judged) // 2]:.0f}s**, "
                f"worst **{max(judged):.0f}s** over {len(judged)} cycles."
            )
    add("")

    add("## Full transaction hashes")
    add("")
    add("| Cycle | Leg | Chain | Transaction hash |")
    add("| --- | --- | --- | --- |")
    legs = [
        ("opened", "Lasna", lasna_url),
        ("requested", "Base Sepolia", base_url),
        ("posted", "Base Sepolia", base_url),
        ("evaluated", "Lasna", lasna_url),
        ("rejected", "Lasna", lasna_url),
        ("noTrade", "Lasna", lasna_url),
        ("rebalanceRequested", "Lasna", lasna_url),
        ("rebalanced", "Base Sepolia", base_url),
        ("autonomousExit", "Lasna", lasna_url),
    ]
    for record in records:
        for key, chain_name, url in legs:
            leg = record.get(key)
            if not leg:
                continue
            add(f"| {record['cycleId']} | {key} | {chain_name} | `{leg['txHash']}` |")
    add("")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deployment", type=Path, default=ROOT / "deployments" / "base-sepolia.json")
    parser.add_argument("--out", type=Path, default=ROOT / "agent" / "ledger" / "chain-events.jsonl")
    parser.add_argument("--markdown", type=Path, default=ROOT / "docs" / "EVIDENCE.md")
    parser.add_argument(
        "--lasna-blocks",
        type=int,
        default=None,
        help="lookback on Lasna; default: from the enforcer's deployment block",
    )
    parser.add_argument(
        "--base-blocks",
        type=int,
        default=None,
        help="lookback on Base Sepolia; default: from the vault's deployment block",
    )
    args = parser.parse_args(argv)

    deployment = load_deployment(args.deployment)
    lasna = ChainClient(rpc_url=deployment["reactive"]["rpc"], chain_id=deployment["reactive"]["chainId"])
    base = ChainClient(rpc_url=deployment["rpc"], chain_id=deployment["chainId"])

    records, meta = build_cycles(deployment, lasna, base, args.lasna_blocks, args.base_blocks)
    write_jsonl(records, args.out, meta)
    write_markdown(records, deployment, args.markdown, meta)

    full = sum(1 for r in records if r["fullCycle"])
    clamped = sum(1 for r in records if r["evaluated"] and r["evaluated"]["clampMask"])
    print(f"cycles: {len(records)}  full: {full}  clamped: {clamped}")
    print(
        f"range:  base {meta['base']['fromBlock']}..{meta['base']['toBlock']}  "
        f"lasna {meta['lasna']['fromBlock']}..{meta['lasna']['toBlock']}"
    )
    print(f"jsonl:  {args.out}")
    print(f"markdown: {args.markdown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
