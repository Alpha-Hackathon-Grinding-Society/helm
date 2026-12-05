"""Uptime is counted from answered cycles on chain, with still-open cycles left out."""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def load():
    spec = importlib.util.spec_from_file_location("helm_uptime", REPO_ROOT / "scripts" / "uptime.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def row(cycle: int, opened_at: int, answered: bool) -> dict:
    return {"cycleId": cycle, "opened": {"openedAt": opened_at}, "posted": {"txHash": "0x"} if answered else None}


def test_windows_and_the_still_open_cycle():
    m = load()
    t = 2_000_000_000
    rows = [row(1, t - 90_000, True), row(2, t - 3_000, False), row(3, t - 2_000, True), row(4, t - 1_000, True), row(5, t, False)]
    s = m.analyse(rows, {"fixCycle": 3, "fixAt": "x", "what": "y"})
    # cycle 5 opened at collection time and is unanswered: not counted yet
    assert (s["wholeRun"]["answered"], s["wholeRun"]["missed"]) == (3, 1)
    assert (s["last24h"]["cycles"], s["last24h"]["answered"]) == (3, 2)  # cycle 1 is older than 24 h
    assert (s["sinceFix"]["cycles"], s["sinceFix"]["answered"], s["sinceFix"]["share"]) == (2, 2, 1.0)


def test_no_fix_recorded_means_no_post_fix_figure():
    m = load()
    s = m.analyse([row(1, 100, True)], None)
    assert s["sinceFix"] is None


def test_misses_are_counted_by_the_kind_of_their_window():
    m = load()
    rows = [row(1, 100, False), row(2, 200, False), row(3, 300, True), row(4, 400, False), row(5, 5_000, True)]
    windows = [{"from": 1, "to": 1, "kind": "host"}, {"from": 2, "to": 3, "kind": "error"}]
    assert m.analyse(rows, None, windows)["missedByKind"] == {"host": 1, "error": 1, "declined": 0, "undiagnosed": 1}


def test_a_host_gap_is_closed_by_the_first_cycle_answered_after_it():
    m = load()
    rows = [row(535, 100, True), row(536, 900, True)]
    rows[0]["posted"]["proposedAt"] = 150
    rows[1]["posted"]["proposedAt"] = 1_000
    gap = {"hostGap": {"kind": "down", "start": 200, "end": 950, "startUtc": "a", "endUtc": "b", "seconds": 750}, "cyclesSkipped": None}
    [closed] = m.analyse(rows, None, [], [gap])["hostGaps"]
    assert closed["firstAnsweredCycle"] == 536 and closed["kind"] == "down"


def test_an_answer_refused_after_its_cycle_expired_is_late_and_one_refused_in_time_is_not():
    m = load()
    t = 2_000_000_000
    late = row(1, t - 5_000, True) | {"expired": {"blockNumber": 100}, "rejected": {"blockNumber": 150, "reasonNames": ["CYCLE_MISMATCH"]}}
    in_time = row(2, t - 4_000, True) | {"rejected": {"blockNumber": 200, "reasonNames": ["STALE"]}, "expired": {"blockNumber": 250}}
    s = m.analyse([late, in_time, row(3, t - 3_000, True)], None)
    assert s["lateAnswers"] == [1]
    assert "1 of the 3 answers (cycle 1) reached the contract after their cycle had expired" in m.late_text(s)
