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


def test_a_stalled_node_cannot_hold_the_sync_past_its_deadline(tmp_path, monkeypatch):
    """Every RPC call of a sync is bounded by the sync's deadline.

    On 1 December the Base RPC stalled its TLS handshakes. Each request waited 60 s, on
    every node, on every retry, and the pool lookup and block number had no deadline at
    all, so the sync thread stayed alive, no new sync could start, and the cache went two
    hours stale while the freshness gate refused cycles 309-316.
    """
    import time

    timeouts: list[float] = []

    def stalled(request, timeout):
        timeouts.append(timeout)
        time.sleep(timeout)
        raise TimeoutError("_ssl.c:990: The handshake operation timed out")

    # The pure-python keccak fallback is slow enough to spend a short test deadline on its
    # own; the selector's value does not matter to a node that never answers.
    monkeypatch.setattr(data, "_keccak_selector", lambda signature: "0x00000000")
    monkeypatch.setattr(data, "DEADLINE_REQUEST_TIMEOUT_SEC", 0.05)
    monkeypatch.setattr(data.urllib.request, "urlopen", stalled)

    started = time.monotonic()
    with pytest.raises(data.RpcError):
        data.sync_history(tmp_path / "bars.jsonl", deadline_sec=0.5)
    elapsed = time.monotonic() - started

    assert elapsed < 2.0, f"the sync outlived its 0.5 s deadline by {elapsed - 0.5:.1f} s"
    assert timeouts and max(timeouts) <= 0.05, "a request was not capped under the deadline"


def test_without_a_deadline_requests_keep_the_long_timeout():
    assert data._request_timeout(None) == 60.0


def test_a_sync_that_times_out_keeps_the_blocks_it_already_read(tmp_path, monkeypatch):
    """A rate-limited backlog must advance the cursor, not restart from zero.

    The live agent once spent twenty hours refusing to post because every sync attempt
    walked the same range, hit the 120 s deadline at the same place and threw away the
    blocks it had read. The cache stayed at 2026-11-28T22:30 while the chain moved on.
    Partial progress is durable now: the meta records the last block actually read, so
    the next attempt resumes after it.
    """
    import json

    pool = data.PoolInfo(
        address="0xpool",
        token0="0xt0",
        token1="0xt1",
        decimals0=18,
        decimals1=6,
        fee_bps=5,
    )
    monkeypatch.setattr(data, "resolve_pool", lambda *args, **kwargs: pool)
    monkeypatch.setattr(data, "get_block_number", lambda *args, **kwargs: 100)
    monkeypatch.setattr(data, "read_meta", lambda path: {"bucket_sec": 900, "last_block": 9})

    class Clock:
        def timestamp(self, block: int) -> int:
            return block * 1000

    monkeypatch.setattr(data.BlockClock, "build", classmethod(lambda cls, *args, **kwargs: Clock()))

    def logs(*args, **kwargs):
        yield {"blockNumber": hex(20), "data": "0x", "topics": []}
        yield {"blockNumber": hex(30), "data": "0x", "topics": []}
        raise data.RpcError("history sync exceeded 1s")

    monkeypatch.setattr(data, "fetch_swap_logs", logs)
    monkeypatch.setattr(
        data, "decode_swap", lambda log, pool: (2.0, 10.0, 0.1, 1.0, 100.0)
    )

    path = tmp_path / "bars.jsonl"
    bars = data.sync_history(path, deadline_sec=1.0)

    meta = json.loads(path.with_suffix(path.suffix + ".meta.json").read_text())
    assert meta["last_block"] == 30, "the cursor did not keep the last block actually read"
    assert meta["last_synced_at"] == 30_000, "the sync timestamp is not the last block's"
    assert any(bar.timestamp == 19_800 for bar in bars), "the first block's swap was lost"
    assert any(bar.timestamp == 29_700 for bar in bars), "the last block's swap was lost"
