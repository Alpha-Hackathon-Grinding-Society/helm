"""Host gaps are labelled by what the clocks say, and carry the cycles they cost."""
from __future__ import annotations

import json

from helm_agent.hostgap import Gap, GapDetector, record, startup_gap


class Clock:
    def __init__(self) -> None:
        self.wall, self.mono = 1_000_000.0, 50.0

    def step(self, wall: float, mono: float) -> None:
        self.wall += wall
        self.mono += mono


def test_a_forward_wall_jump_without_monotonic_time_is_a_suspend():
    c = Clock()
    d = GapDetector(180, wall=lambda: c.wall, mono=lambda: c.mono)
    c.step(5, 5)
    assert d.tick() is None
    c.step(3 * 3600, 4)  # the laptop slept for three hours
    gap = d.tick()
    assert gap.kind == "suspended" and int(gap.end - gap.start) == 3 * 3600


def test_a_pass_that_takes_too_long_in_both_clocks_is_a_stall():
    c = Clock()
    d = GapDetector(180, wall=lambda: c.wall, mono=lambda: c.mono)
    c.step(300, 300)  # a slow pass (a proposal plus a reconcile) is not a stall
    assert d.tick() is None
    c.step(5056, 5056)  # 4 Dec: the VM ran out of memory and thrashed for 84 minutes, no clock jump
    assert d.tick().kind == "stalled"


def test_an_old_heartbeat_at_startup_is_the_agent_being_down(tmp_path):
    beat = tmp_path / "heartbeat"
    beat.write_text("1000000\n")
    assert startup_gap(beat, 1_000_100) is None
    gap = startup_gap(beat, 1_002_460)
    assert gap.kind == "down" and gap.end - gap.start == 2460


def test_the_ledger_row_names_the_cycle_range(tmp_path):
    path = tmp_path / "host-gaps.jsonl"
    gap = Gap("suspended", 1_796_383_287, 1_796_394_593, skipped=[506, 507, 516])
    record(gap, path)
    row = json.loads(path.read_text())
    assert row["hostGap"]["kind"] == "suspended"
    assert row["cyclesSkipped"] == [506, 516] and row["cyclesSkippedCount"] == 3
    assert "cycles 506–516 skipped" in gap.line()


def test_the_loop_writes_one_gap_with_the_closed_cycles(tmp_path, monkeypatch):
    """Drive Agent.run's gap path: an old heartbeat, one pass that skips two closed cycles."""
    from helm_agent import listener

    agent = listener.Agent.__new__(listener.Agent)
    agent.ledger_path = tmp_path / "cycles.jsonl"
    (tmp_path / "heartbeat").write_text("1000\n")
    agent.base = type("B", (), {"block_number": lambda self: 10})()
    agent.reactive = agent.base
    agent.vault = "0x0"
    agent.poll_interval_sec = 0
    agent.base_cursor = agent.lasna_cursor = agent.rebalance_cursor = 0
    monkeypatch.setattr(agent, "_block_number", lambda client, fallback: 10, raising=False)
    monkeypatch.setattr(agent, "_recover_unreconciled", lambda wait: None, raising=False)
    monkeypatch.setattr(agent, "_cached_history", lambda: [], raising=False)
    monkeypatch.setattr(agent, "_history_is_fresh", lambda history: True, raising=False)
    monkeypatch.setattr(listener.chain_mod, "read_decision_requests", lambda *a: [])
    agent.entries = []

    def one_pass(requests, history, llm_timeout_sec, reconcile_wait):
        agent._skipped_closed += [518, 521]
        return True, 1

    monkeypatch.setattr(agent, "_answer_requests", one_pass, raising=False)
    monkeypatch.setattr(listener.time, "sleep", lambda s: None)
    agent.run(max_cycles=1, sync_history_each_cycle=False)
    row = json.loads((tmp_path / "host-gaps.jsonl").read_text())
    assert row["hostGap"]["kind"] == "down" and row["cyclesSkipped"] == [518, 521]
    assert float((tmp_path / "heartbeat").read_text()) > 1000
