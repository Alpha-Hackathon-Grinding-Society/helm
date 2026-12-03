"""Every scripted move must be labelled everywhere it appears.

The audit's finding C9 was that the documentation presented the result of a scripted
18,000 bps price move as if it were the system's own performance. A disclaimer in one
place is not a fix: the label has to travel with the number, so that the README, the
evidence file, the claims registry and the dashboard all say the same thing about the same
transaction.

The mechanism is a registry, `deployments/scenarios.json`, written by the scripts that
apply a scenario and read by every generator. These tests pin the two halves:

  * the registry itself: appending, linking the contract's reaction, and looking a
    transaction up;
  * the collector's labelling: a cycle is marked as scripted only when one of its own
    transaction hashes is the hash the registry recorded, and the evidence document
    carries the disclosure whether or not a cycle matched.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = REPO_ROOT / "scripts"
COLLECT_PATH = SCRIPTS / "collect-evidence.py"
SCENARIOS_PATH = SCRIPTS / "scenarios.py"

sys.path.insert(0, str(REPO_ROOT / "agent"))
sys.path.insert(0, str(SCRIPTS))


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


scenarios = load_module("helm_scenarios", SCENARIOS_PATH)
collector = load_module("helm_collect_evidence", COLLECT_PATH)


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


def shock_scenario() -> dict:
    return {
        "id": "price_shock-1",
        "kind": "price_shock",
        "shockBps": 18000,
        "amountUsd": 0,
        "base": {"txHash": "0x" + "aa" * 32, "blockNumber": 2_000},
        "lasna": {"txHash": "0x" + "bb" * 32, "blockNumber": 700},
        "note": "scripted",
    }


def test_a_scenario_round_trips_through_the_registry(tmp_path: Path) -> None:
    path = tmp_path / "scenarios.json"

    first = scenarios.append({"kind": "price_shock", "shockBps": 18000, "base": {"txHash": "0xaa"}}, path)
    second = scenarios.append({"kind": "price_shock", "shockBps": 1800, "base": {"txHash": "0xbb"}}, path)

    assert first["id"] == "price_shock-1"
    assert second["id"] == "price_shock-2"
    assert [record["shockBps"] for record in scenarios.load(path)] == [18000, 1800]


def test_the_contracts_reaction_can_be_attached_to_a_scenario(tmp_path: Path) -> None:
    path = tmp_path / "scenarios.json"
    scenarios.append({"kind": "price_shock", "shockBps": 18000, "base": {"txHash": "0xaa"}}, path)

    linked = scenarios.link("0xaa", "0xbb", 700, path)

    assert linked is not None
    assert linked["lasna"] == {"txHash": "0xbb", "blockNumber": 700}
    assert scenarios.load(path)[0]["lasna"]["txHash"] == "0xbb"


def test_a_transaction_is_found_on_either_chain(tmp_path: Path) -> None:
    path = tmp_path / "scenarios.json"
    scenarios.append(
        {
            "kind": "market_maker_swap",
            "amountUsd": 25000,
            "base": {"txHash": "0xaa"},
            "lasna": {"txHash": "0xbb"},
        },
        path,
    )

    assert scenarios.for_transaction("0xAA", path)["amountUsd"] == 25000
    assert scenarios.for_transaction("0xbb", path)["kind"] == "market_maker_swap"
    assert scenarios.for_transaction("0xcc", path) is None


def test_a_cycle_is_labelled_only_by_its_own_transaction() -> None:
    record = {
        "cycleId": 7,
        "autonomousExit": {"txHash": "0x" + "bb" * 32},
        "opened": None,
        "requested": None,
        "posted": None,
        "evaluated": None,
        "clamped": None,
        "rejected": None,
        "noTrade": None,
        "rebalanced": None,
        "expired": None,
        "positionSynced": None,
    }

    matched = collector.scenario_for_record(record, [shock_scenario()])
    assert matched is not None
    assert matched["kind"] == "price_shock"
    assert matched["shockBps"] == 18000

    record["autonomousExit"] = {"txHash": "0x" + "cc" * 32}
    assert collector.scenario_for_record(record, [shock_scenario()]) is None


def test_a_market_maker_swap_does_not_label_a_cycle_by_time() -> None:
    """A swap is not a cycle transaction, so it must not be attached to one by guesswork."""
    record = {
        "cycleId": 8,
        "autonomousExit": None,
        "opened": {"txHash": "0x" + "11" * 32},
        "requested": None,
        "posted": None,
        "evaluated": None,
        "clamped": None,
        "rejected": None,
        "noTrade": None,
        "rebalanced": None,
        "expired": None,
        "positionSynced": None,
    }
    swap = {
        "id": "market_maker_swap-1",
        "kind": "market_maker_swap",
        "amountUsd": 25000,
        "base": {"txHash": "0x" + "aa" * 32, "blockNumber": 2_000},
        "lasna": {},
    }

    assert collector.scenario_for_record(record, [swap]) is None


def test_the_evidence_document_carries_the_disclosure(tmp_path: Path) -> None:
    out = tmp_path / "EVIDENCE.md"
    meta = {
        "generatedAt": "now",
        "base": {"rpc": "x", "fromBlock": 1, "toBlock": 2},
        "lasna": {"rpc": "y", "fromBlock": 1, "toBlock": 2},
        "scenarios": [shock_scenario()],
    }

    collector.write_markdown([], deployment(), out, meta)

    text = out.read_text()
    assert "## Scripted scenarios" in text
    assert "18,000 bps" in text
    assert shock_scenario()["base"]["txHash"] in text
    assert "not a return" in text


def test_the_evidence_document_says_so_when_nothing_is_scripted(tmp_path: Path) -> None:
    out = tmp_path / "EVIDENCE.md"
    meta = {
        "generatedAt": "now",
        "base": {"rpc": "x", "fromBlock": 1, "toBlock": 2},
        "lasna": {"rpc": "y", "fromBlock": 1, "toBlock": 2},
        "scenarios": [],
    }

    collector.write_markdown([], deployment(), out, meta)

    assert "No scripted scenarios are recorded" in out.read_text()


def test_the_registry_records_what_the_cli_was_told(tmp_path: Path) -> None:
    path = tmp_path / "scenarios.json"
    completed = subprocess.run(
        [
            sys.executable,
            str(SCENARIOS_PATH),
            "--file",
            str(path),
            "add",
            "--kind",
            "market_maker_swap",
            "--amount-usd",
            "25000",
            "--base-tx",
            "0xaa",
            "--base-block",
            "123",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
    record = scenarios.load(path)[0]
    assert record["amountUsd"] == 25000
    assert record["base"] == {"txHash": "0xaa", "blockNumber": 123}


def test_a_cycle_keeps_its_own_proposal_when_a_later_one_arrives() -> None:
    """A second proposal for the same cycle must not overwrite the agent's own.

    The operator posts a deliberately stale proposal to show the refusal guard. That
    proposal arrives after the agent's answer, and the collector used to overwrite the
    cycle's proposal with it — so the evidence said the agent had posted the scripted
    proposal, which is false.
    """
    record = {"posted": None, "extraPosted": []}

    collector.record_posted(record, {"txHash": "0x" + "11" * 32, "lpShareBps": 9000})
    collector.record_posted(record, {"txHash": "0x" + "22" * 32, "lpShareBps": 3000})

    assert record["posted"]["txHash"] == "0x" + "11" * 32
    assert [entry["txHash"] for entry in record["extraPosted"]] == ["0x" + "22" * 32]


def synthetic_cycle() -> dict:
    """A cycle that ended in a no-trade and then had a later proposal refused."""
    return {
        "cycleId": 5,
        "outcome": "no_trade",
        "fullCycle": True,
        "opened": {"txHash": "0x" + "a1" * 32, "openedAt": 1, "blockNumber": 10},
        "requested": {"txHash": "0x" + "a2" * 32, "blockNumber": 11},
        "posted": {"txHash": "0x" + "a3" * 32, "lpShareBps": 7815, "proposedAt": 2},
        "extraPosted": [{"txHash": "0x" + "a4" * 32, "lpShareBps": 3000}],
        "evaluated": {
            "txHash": "0x" + "a5" * 32,
            "modelLpShareBps": 7815,
            "finalLpShareBps": 0,
            "clampMask": 33,
            "clampNames": ["LP_ABOVE_MAX", "ECONOMIC_VETO"],
            "evaluatedAt": 3,
            "blockNumber": 12,
        },
        "clamped": None,
        "rejected": {
            "txHash": "0x" + "a6" * 32,
            "reason": 1,
            "reasonNames": ["CYCLE_MISMATCH"],
            "blockNumber": 13,
        },
        "noTrade": {
            "txHash": "0x" + "a5" * 32,
            "currentLpShareBps": 0,
            "targetLpShareBps": 0,
            "blockNumber": 12,
        },
        "rebalanced": None,
        "rebalanceRequested": None,
        "expired": None,
        "autonomousExit": None,
        "forecastGraded": None,
        "scenario": None,
    }


def test_the_refusal_is_not_hidden_by_the_no_trade(tmp_path: Path) -> None:
    """Both transactions the chain produced have to be in the document."""
    out = tmp_path / "EVIDENCE.md"
    meta = {
        "generatedAt": "now",
        "base": {"rpc": "x", "fromBlock": 1, "toBlock": 2},
        "lasna": {"rpc": "y", "fromBlock": 1, "toBlock": 2},
        "deploymentBlock": 1,
        "reactiveDeploymentBlock": 1,
        "scenarios": [],
    }
    collector.write_markdown([synthetic_cycle()], deployment(), out, meta)

    text = out.read_text()
    rows = [line for line in text.splitlines() if line.startswith("| 5 |")]
    assert rows, "the cycle has no row in the document"
    # The link form, not the bare hash: the full-hash table at the bottom of the
    # document lists every transaction anyway, and it is not the table under test.
    no_trade_tx = "0x" + "a5" * 32
    refusal_tx = "0x" + "a6" * 32
    no_trade_link = f"`{no_trade_tx[:8]}…`](https://lasna.example/tx/{no_trade_tx})"
    refusal_link = f"`{refusal_tx[:8]}…`](https://lasna.example/tx/{refusal_tx})"
    assert any(no_trade_link in row for row in rows), "the no-trade transaction is missing"
    assert any(refusal_link in row for row in rows), "the refusal is missing from the row"
    assert "CYCLE_MISMATCH" in text


def test_the_committed_registry_is_well_formed() -> None:
    """The file the generators read is in the repository, so it has to parse and be checkable."""
    path = REPO_ROOT / "deployments" / "scenarios.json"
    if not path.exists():
        return

    payload = json.loads(path.read_text())
    records = payload["scenarios"] if isinstance(payload, dict) else payload
    for record in records:
        assert record["kind"] in scenarios.KIND_NOTES
        assert record["base"]["txHash"].startswith("0x")
        assert record.get("note")


def replay_scenario() -> dict:
    return {
        "id": "history_replay-1",
        "kind": "history_replay",
        "bars": 24,
        "base": {"txHash": "0x" + "cc" * 32, "blockNumber": None},
        "reactions": [],
        "note": "replayed",
    }


def test_a_replay_reaction_is_linked_by_its_own_transaction(tmp_path: Path) -> None:
    path = tmp_path / "scenarios.json"
    scenarios.save([replay_scenario()], path)
    verdict = "0x" + "dd" * 32
    record = scenarios.add_reaction("0x" + "cc" * 32, 412, verdict, "lasna", 9_900_000, path)
    assert record["reactions"] == [
        {"cycleId": 412, "txHash": verdict, "chain": "lasna", "blockNumber": 9_900_000}
    ]
    # linking the same transaction twice does not duplicate it
    scenarios.add_reaction("0x" + "cc" * 32, 412, verdict, "lasna", 9_900_000, path)
    assert len(scenarios.load(path)[0]["reactions"]) == 1
    assert scenarios.for_transaction(verdict.upper().replace("0X", "0x"), path)["id"] == "history_replay-1"


def test_the_collector_labels_a_cycle_decided_on_replayed_flow() -> None:
    verdict = "0x" + "dd" * 32
    replay = replay_scenario()
    replay["reactions"] = [{"cycleId": 412, "txHash": verdict, "chain": "lasna"}]
    record = {"cycleId": 412, "evaluated": {"txHash": verdict}}
    label = collector.scenario_for_record(record, [replay])
    assert label and label["kind"] == "history_replay"
    # a cycle that is not linked is not labelled by time or proximity
    assert collector.scenario_for_record({"evaluated": {"txHash": "0x" + "ee" * 32}}, [replay]) is None


def test_history_replay_has_a_disclosure() -> None:
    note = scenarios.KIND_NOTES["history_replay"]
    assert "real" in note and "mock pool" in note and "not strategy performance" in note
