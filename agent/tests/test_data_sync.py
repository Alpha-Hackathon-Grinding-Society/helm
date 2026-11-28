"""The market cache must survive a crash, go stale loudly, and never walk forever."""

import math

import pytest

from helm_agent import data
from helm_agent.data import Bar, MAX_HISTORY_AGE_SEC, history_age_sec, read_bars, write_bars


def bar(timestamp: int, price: float = 1.0) -> Bar:
    return Bar(
        timestamp=timestamp,
        price=price,
        volume_usd=1.0,
        fees_usd=0.0,
        swaps=1,
    )


def test_a_failed_cache_replace_keeps_the_previous_bars(tmp_path, monkeypatch):
    path = tmp_path / "bars.jsonl"
    write_bars([bar(1)], path)

    def fail(source, destination):
        raise OSError("disk full")

    monkeypatch.setattr(data.os, "replace", fail)

    with pytest.raises(OSError):
        write_bars([bar(2, price=2.0)], path)

    # The reader (another thread) must never see a truncated cache.
    assert [row.timestamp for row in read_bars(path)] == [1]
    assert [row.price for row in read_bars(path)] == [1.0]
    assert not path.with_suffix(path.suffix + ".tmp").exists()


def test_history_older_than_two_bars_is_stale():
    now = 1_000_000
    fresh = [bar(now - 60)]
    stale = [bar(now - MAX_HISTORY_AGE_SEC - 1)]

    assert history_age_sec(fresh, now) <= MAX_HISTORY_AGE_SEC
    assert history_age_sec(stale, now) > MAX_HISTORY_AGE_SEC
    assert history_age_sec([], now) == math.inf


def test_a_log_walk_that_runs_past_its_deadline_stops(monkeypatch):
    monkeypatch.setattr(data, "max_range_for", lambda *args, **kwargs: 100)

    with pytest.raises(data.RpcError, match="exceeded"):
        list(data.fetch_swap_logs("0xpool", 0, 999, deadline_sec=-1))
