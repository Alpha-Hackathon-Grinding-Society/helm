"""The evidence collector must read the run from its deployment, and say what it read.

The audit found `scripts/collect-evidence.py` defaulting to a fixed lookback — 250,000
Base blocks — while the deployment was millions of blocks old. The collector therefore
missed the deposit, the first cycles and the autonomous exit, and the committed evidence
file described a run that never happened. Worse, it failed silently: the script printed
its counts and exited zero.

These tests pin the behaviour:

  * with no lookback argument the window starts at the deployment block recorded in the
    deployment record, on both chains;
  * a window that does not contain the first deposit or the first cycle is a loud failure,
    not a partial evidence file;
  * the output carries the block range and the RPCs it was collected from.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
COLLECT_PATH = REPO_ROOT / "scripts" / "collect-evidence.py"

sys.path.insert(0, str(REPO_ROOT / "agent"))

from helm_agent.chain import (  # noqa: E402
    CYCLE_OPENED_TOPIC,
    DEPOSITED_TOPIC,
    Log,
)


def load_collector():
    spec = importlib.util.spec_from_file_location("helm_collect_evidence", COLLECT_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["helm_collect_evidence"] = module
    spec.loader.exec_module(module)
    return module


collector = load_collector()


def word(value: int) -> str:
    return f"{value:064x}"


class FakeChain:
    """A chain that only knows the blocks and logs the test gives it."""

    def __init__(self, rpc_url: str, head: int, logs: list[Log]):
        self.rpc_url = rpc_url
        self.chain_id = 1
        self._head = head
        self._logs = logs
        self.requested: list[tuple[int, int]] = []

    def block_number(self) -> int:
        return self._head

    def block_timestamp(self, block_number: int) -> int:
        return 1_700_000_000

    def get_logs(self, address, topics, from_block, to_block, max_range=25_000):
        self.requested.append((from_block, to_block))
        return [log for log in self._logs if from_block <= log.block_number <= to_block]


def deposit_log(block: int) -> Log:
    return Log(
        address="0xvault",
        topics=[DEPOSITED_TOPIC, "0x" + "00" * 24 + "11" * 20],
        data="0x" + word(100_000 * 10**18) + word(100_000 * 10**18),
        block_number=block,
        transaction_hash="0x" + "ab" * 32,
        log_index=0,
    )


def cycle_log(block: int, cycle_id: int = 1) -> Log:
    return Log(
        address="0xreactive",
        topics=[CYCLE_OPENED_TOPIC, "0x" + word(cycle_id)],
        data="0x" + word(2000 * 10**18) + word(300) + word(100) + word(1_700_000_000),
        block_number=block,
        transaction_hash="0x" + "cd" * 32,
        log_index=0,
    )


def deployment() -> dict:
    return {
        "chainId": 84532,
        "rpc": "https://base.example",
        "explorer": "https://base.example",
        "vault": "0xvault",
        "deploymentBlock": 1_000,
        "reactive": {
            "chainId": 5318007,
            "rpc": "https://lasna.example",
            "explorer": "https://lasna.example",
            "address": "0xreactive",
            "deploymentBlock": 500,
        },
    }


def test_the_window_starts_at_the_deployment_block(tmp_path: Path) -> None:
    base = FakeChain("https://base.example", 9_000, [deposit_log(1_001)])
    lasna = FakeChain("https://lasna.example", 800, [cycle_log(501)])

    records, meta = collector.build_cycles(deployment(), lasna, base)

    assert base.requested == [(1_000, 9_000)]
    assert lasna.requested == [(500, 800)]
    assert meta["base"]["fromBlock"] == 1_000
    assert meta["lasna"]["fromBlock"] == 500
    assert meta["base"]["rpc"] == "https://base.example"
    assert meta["lasna"]["rpc"] == "https://lasna.example"
    assert len(records) == 1


def test_a_fixed_lookback_still_works_when_it_is_asked_for(tmp_path: Path) -> None:
    base = FakeChain("https://base.example", 9_000, [deposit_log(8_000)])
    lasna = FakeChain("https://lasna.example", 800, [cycle_log(700)])

    _, meta = collector.build_cycles(deployment(), lasna, base, lasna_blocks=100, base_blocks=1_000)

    assert base.requested == [(8_000, 9_000)]
    assert lasna.requested == [(700, 800)]


def test_a_window_without_the_first_deposit_is_a_loud_failure() -> None:
    base = FakeChain("https://base.example", 9_000, [])  # no deposit in range
    lasna = FakeChain("https://lasna.example", 800, [cycle_log(501)])

    with pytest.raises(SystemExit) as excinfo:
        collector.build_cycles(deployment(), lasna, base)

    assert "Deposited" in str(excinfo.value)


def test_a_window_without_the_first_cycle_is_a_loud_failure() -> None:
    base = FakeChain("https://base.example", 9_000, [deposit_log(1_001)])
    lasna = FakeChain("https://lasna.example", 800, [])  # no cycle in range

    with pytest.raises(SystemExit) as excinfo:
        collector.build_cycles(deployment(), lasna, base)

    assert "CycleOpened" in str(excinfo.value)


def test_a_deployment_record_without_a_block_cannot_be_scanned() -> None:
    record = deployment()
    del record["deploymentBlock"]
    base = FakeChain("https://base.example", 9_000, [deposit_log(1_001)])
    lasna = FakeChain("https://lasna.example", 800, [cycle_log(501)])

    with pytest.raises(SystemExit) as excinfo:
        collector.build_cycles(record, lasna, base)

    assert "deploymentBlock" in str(excinfo.value)


def test_the_jsonl_carries_the_collection_range_as_a_header(tmp_path: Path) -> None:
    out = tmp_path / "chain-events.jsonl"
    meta = {"generatedAt": "now", "base": {"fromBlock": 1, "toBlock": 2, "rpc": "x"}}
    records = [{"cycleId": 1, "fullCycle": True}]

    collector.write_jsonl(records, out, meta)

    lines = [json.loads(line) for line in out.read_text().splitlines() if line.strip()]
    assert lines[0]["_meta"] == meta
    assert lines[1] == records[0]


def test_a_reader_can_tell_the_header_from_the_cycles(tmp_path: Path) -> None:
    """The claims registry and the dashboard both read this file; neither may count the header."""
    out = tmp_path / "chain-events.jsonl"
    collector.write_jsonl([{"cycleId": 1, "fullCycle": True}], out, {"generatedAt": "now"})

    rows = [json.loads(line) for line in out.read_text().splitlines() if line.strip()]
    cycles = [row for row in rows if "_meta" not in row]

    assert len(cycles) == 1
    assert cycles[0]["cycleId"] == 1
