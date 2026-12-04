"""A run of expired cycles is split by cause, and what no window covers stays undiagnosed."""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def load():
    spec = importlib.util.spec_from_file_location("helm_collect_evidence", REPO_ROOT / "scripts" / "collect-evidence.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_sleep_then_unexplained_misses_are_two_segments():
    m = load()
    sleep = {"from": 294, "to": 299, "cause": "the laptop slept: its lid was closed"}
    run = [{"cycleId": c} for c in range(294, 303)]
    segments = m.segment_runs([run, [{"cycleId": 304}]], [sleep])
    shape = [(seg[0]["cycleId"], seg[-1]["cycleId"], window and window["cause"]) for seg, window in segments]
    assert shape == [(294, 299, sleep["cause"]), (300, 302, None), (304, 304, None)]


def test_two_runs_without_a_window_are_not_merged():
    m = load()
    segments = m.segment_runs([[{"cycleId": 1}], [{"cycleId": 3}]], [])
    assert [len(seg) for seg, _ in segments] == [1, 1]
