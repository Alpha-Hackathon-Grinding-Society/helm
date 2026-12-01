"""The submission gate has to notice when the system is dead.

The audit found `scripts/verify-deployment.sh` passing 26/26 while the agent had been
dead for twelve hours, forty-two cycles had gone unanswered, and the committed evidence
file ended eight cycles before the chain. The gate counted rows in a file and called
that evidence. A gate that passes while the system is dead is worse than no gate.

These tests pin the three questions the liveness gate now answers:

  1. has the enforcer stopped reacting?
  2. has the agent stopped answering?
  3. was the evidence file complete for the moment it was collected?

Question 3 deliberately does not compare the committed file with the live cycle counter.
A snapshot is expected to fall behind as the chain advances; treating that as a failure
made the gate fail on a correct file, which is how a gate stops being read.

They also pin the cadence arithmetic, because the limit on how stale the agent may be
comes from the cron topic the deployment record names: an agent that missed four cycles
is dead, and a faster cadence must not make the gate twitchy.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
LIVENESS_PATH = REPO_ROOT / "scripts" / "liveness.py"

CADENCE_1000 = "0xe20b31294d84c3661ddc8f423abb9c70310d0cf172aa2714ead78029b325e3f4"
CADENCE_10 = "0x04463f7c1651e6b9774d7f85c85bb94654e3c46ca79b0c16fb16d4183307b687"


def load_liveness():
    spec = importlib.util.spec_from_file_location("helm_liveness", LIVENESS_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["helm_liveness"] = module
    spec.loader.exec_module(module)
    return module


liveness = load_liveness()


def statuses(results) -> list[str]:
    return [status for status, _, _ in results]


def test_the_cron_topic_decides_the_cadence() -> None:
    assert liveness.cadence_seconds(CADENCE_1000) == 1000
    assert liveness.cadence_seconds(CADENCE_10) == 10
    # An unknown topic is treated as the slowest live cadence rather than as "no limit".
    assert liveness.cadence_seconds("0xdeadbeef") == 1000


def test_the_agent_limit_is_four_cycles_with_an_hour_of_floor() -> None:
    assert liveness.agent_age_limit(1000) == 4000
    assert liveness.agent_age_limit(10) == 3600
    assert liveness.agent_age_limit(10000) == 40000


def test_a_dead_enforcer_fails() -> None:
    results = liveness.checks(
        cron_topic=CADENCE_1000,
        live_cycle=40,
        last_react=1000,
        now=1000 + 7200,
        last_proposal_block=100,
        base_head=200,
        evidence_cycle=40,
        evidence_newest_at=1000,
        evidence_collected_at=1000,
    )
    assert "fail" in statuses(results)
    assert any("has not reacted" in message for _, message, _ in results)


def test_a_live_enforcer_passes() -> None:
    results = liveness.checks(
        cron_topic=CADENCE_1000,
        live_cycle=40,
        last_react=1000,
        now=1000 + 60,
        last_proposal_block=100,
        base_head=200,
        evidence_cycle=40,
        evidence_newest_at=1000,
        evidence_collected_at=1000,
    )
    assert "fail" not in statuses(results)


def test_a_dead_agent_fails_even_though_the_enforcer_is_alive() -> None:
    """The audit's case: the enforcer kept opening cycles while nobody answered them."""
    now = 10_000_000
    results = liveness.checks(
        cron_topic=CADENCE_1000,
        live_cycle=850,
        last_react=now - 10,
        now=now,
        # The last proposal was three hours old: 21,600 seconds, 108,000 Base blocks.
        last_proposal_block=1000 - 108_000,
        base_head=1000,
        evidence_cycle=807,
        evidence_newest_at=10_000_000,
        evidence_collected_at=10_000_000,
    )
    assert "fail" in statuses(results)
    assert any("last proposal" in message for _, message, _ in results)


def test_a_snapshot_already_partial_when_collected_fails() -> None:
    """The collector wrote the file three hours after its newest cycle opened."""
    results = liveness.checks(
        cron_topic=CADENCE_1000,
        live_cycle=850,
        last_react=1000,
        now=1000 + 10,
        last_proposal_block=100,
        base_head=200,
        evidence_cycle=807,
        evidence_newest_at=1_000_000,
        evidence_collected_at=1_000_000 + 3 * 3600,
    )
    assert "fail" in statuses(results)
    assert any("after its newest cycle opened" in message for _, message, _ in results)


def test_a_snapshot_complete_when_collected_passes_after_the_chain_advances() -> None:
    """A committed file ages; that is not a defect and must not fail the gate."""
    results = liveness.checks(
        cron_topic=CADENCE_1000,
        live_cycle=900,
        last_react=1000,
        now=1000 + 10,
        last_proposal_block=100,
        base_head=200,
        evidence_cycle=850,
        evidence_newest_at=1_000_000,
        evidence_collected_at=1_000_060,
    )
    assert "fail" not in statuses(results)
    assert any("complete when collected" in message for _, message, _ in results)


def test_the_evidence_reader_returns_the_snapshot_times(tmp_path: Path) -> None:
    path = tmp_path / "chain-events.jsonl"
    path.write_text(
        "\n".join(
            [
                json.dumps({"_meta": {"generatedAt": "2026-12-01T05:44:59+00:00"}}),
                json.dumps({"cycleId": 3, "fullCycle": True, "opened": {"openedAt": 1_000}}),
                json.dumps({"cycleId": 9, "fullCycle": True, "opened": {"openedAt": 1_900}}),
            ]
        )
        + "\n"
    )

    last, newest_at, collected_at = liveness.evidence_snapshot(path)
    assert last == 9
    assert newest_at == 1_900
    assert collected_at == 1_796_103_899


def test_a_missing_evidence_file_is_reported_as_missing(tmp_path: Path) -> None:
    assert liveness.evidence_snapshot(tmp_path / "not-there.jsonl") == (None, None, None)
