"""The claims registry must point at the transactions that actually did the thing.

The claims registry is the judge's index: if a row says "the contract refused the
proposal" and links to a transaction that says something else, the registry is worse
than no registry. Three bugs are pinned here, all of which were live:

  * the "refused" row linked the cycle's ordinary verdict, not the refusal, so the
    label and the hash disagreed;
  * the "acted with no proposal" row linked the Base callback but never the Lasna
    `AutonomousExit`, which is the decision itself;
  * the agent's ledger was read from a hard-coded filename, so a live run whose
    ledger had a different name reported zero answered cycles.

The test reads the same artifacts the registry reads, so it holds as the run grows:
the expectations are derived from the registry and the chain ledger, never typed in.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CLAIMS_PATH = REPO_ROOT / "scripts" / "claims.py"
SCENARIOS_PATH = REPO_ROOT / "scripts" / "scenarios.py"
ARTIFACT = REPO_ROOT / "contracts" / "out" / "HelmVault.sol" / "HelmVault.json"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


scenarios = load_module("helm_scenarios_claims", SCENARIOS_PATH)


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict):
            rows.append(record)
    return rows


def deployment_record() -> dict:
    return json.loads((REPO_ROOT / "deployments" / "base-sepolia.json").read_text())


def registry() -> list[dict]:
    return scenarios.load(REPO_ROOT / "deployments" / "scenarios.json")


def generate(tmp_path: Path) -> str:
    """Run the generator the way a judge would, without the test suites."""
    out = tmp_path / "CLAIMS.md"
    completed = subprocess.run(
        [sys.executable, str(CLAIMS_PATH), "--skip-tests", "--out", str(out)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    return out.read_text()


def row_for(text: str, label: str) -> str | None:
    for line in text.splitlines():
        if line.startswith(f"| {label} |"):
            return line
    return None


def test_the_deployment_record_names_the_ledger() -> None:
    """A record without a ledger is an error, not a silent zero."""
    claims = load_module("helm_claims_ledger", CLAIMS_PATH)

    assert claims.resolve_ledger({"ledger": "agent/ledger/cycles-v2.jsonl"}, REPO_ROOT) == (
        REPO_ROOT / "agent" / "ledger" / "cycles-v2.jsonl"
    )
    with pytest.raises(ValueError):
        claims.resolve_ledger({}, REPO_ROOT)


def test_the_live_record_and_the_agent_agree_on_the_ledger() -> None:
    record = deployment_record()
    assert record.get("ledger"), "the deployment record does not name its ledger"
    assert (REPO_ROOT / record["ledger"]).exists(), "the named ledger is not in the repository"


@pytest.mark.skipif(not ARTIFACT.exists(), reason="run 'cd contracts && forge build' first")
def test_the_answered_cycle_count_is_not_zero(tmp_path: Path) -> None:
    text = generate(tmp_path)
    row = row_for(text, "Cycles the agent answered and logged")
    assert row is not None, "the claims registry has no answered-cycle row"
    value = int(row.split("**")[1])
    assert value >= 1, "the registry reports zero answered cycles for a live run"


@pytest.mark.skipif(not ARTIFACT.exists(), reason="run 'cd contracts && forge build' first")
def test_the_refused_row_links_the_refusal(tmp_path: Path) -> None:
    text = generate(tmp_path)
    refused = [s for s in registry() if s.get("kind") == "rejected_proposal"]
    if not refused:
        pytest.skip("this deployment has no scripted refusal to point at")

    reaction = (refused[0].get("lasna") or {}).get("txHash")
    assert reaction, "the scripted refusal has no recorded reaction"

    row = row_for(text, "the contract refused the proposal")
    assert row is not None, "the claims registry has no refused row"
    assert reaction in row, "the refused row does not link the refusal transaction"
    assert "CYCLE_MISMATCH" in row


@pytest.mark.skipif(not ARTIFACT.exists(), reason="run 'cd contracts && forge build' first")
def test_the_exit_row_links_the_autonomous_exit(tmp_path: Path) -> None:
    chain_rows = read_jsonl(REPO_ROOT / "agent" / "ledger" / "chain-events.jsonl")
    exits = [r for r in chain_rows if (r.get("autonomousExit") or {}).get("txHash")]
    if not exits:
        pytest.skip("this deployment has no autonomous exit yet")

    exit_tx = exits[0]["autonomousExit"]["txHash"]
    text = generate(tmp_path)
    row = row_for(text, "the contract acted with no proposal")
    assert row is not None, "the claims registry has no autonomous-exit row"
    assert exit_tx in row, "the exit row does not link the AutonomousExit transaction"


@pytest.mark.skipif(not ARTIFACT.exists(), reason="run 'cd contracts && forge build' first")
def test_every_scripted_scenario_is_named(tmp_path: Path) -> None:
    text = generate(tmp_path)
    for scenario in registry():
        assert scenario["id"] in text, f"{scenario['id']} is not in the claims registry"
        base_tx = (scenario.get("base") or {}).get("txHash")
        if base_tx:
            assert base_tx in text, f"{scenario['id']} has no transaction in the registry"
