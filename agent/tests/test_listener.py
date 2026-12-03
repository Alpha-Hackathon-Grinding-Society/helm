"""The agent loop's safety properties: a receipt is not a success, the vault is the truth,
and a failed cycle is retried instead of being skipped behind a cursor.
"""

import json

import pytest

from helm_agent import chain as chain_mod
from helm_agent import listener
from helm_agent.chain import DecisionRequest, ProposalReverted, ReactiveState, VaultState
from helm_agent.listener import Agent

VAULT = "0x00000000000000000000000000000000000000v1"
REACTIVE = "0x00000000000000000000000000000000000000r1"

LIMITS = {
    "lpShareMinBps": 0,
    "lpShareMaxBps": 4000,
    "rangeWidthMinBps": 500,
    "rangeWidthMaxBps": 4000,
    "cooldownSec": 20,
    "volExitLevelBps": 1200,
    "minTradeBps": 1000,
    "freshnessSec": 600,
}


def vault_state(rate_bps: int = 137, lp_share_bps: int = 4200) -> VaultState:
    return VaultState(
        address=VAULT,
        owner="0x00000000000000000000000000000000000000o1",
        agent="0x00000000000000000000000000000000000000a1",
        paused=False,
        limits_set=True,
        total_value_usd=100_000_000_000,
        lp_share_bps=lp_share_bps,
        lending_share_bps=10_000 - lp_share_bps,
        current_lp_share_bps=lp_share_bps,
        current_range_width_bps=2000,
        last_requested_cycle_id=7,
        last_executed_cycle_id=6,
        price_e18=1_800_000_000_000_000_000_000,
        rate_bps=rate_bps,
        limits=dict(LIMITS),
    )


def reactive_state(lp_share_bps: int = 9999) -> ReactiveState:
    return ReactiveState(
        address=REACTIVE,
        cycle_id=7,
        pending_cycle_id=0,
        current_lp_share_bps=lp_share_bps,
        vol_bps=100,
        rate_bps=300,
        fee_apr_bps=0,
        last_executed_cycle_id=6,
        graded_forecasts=0,
        limits_set=True,
        paused=False,
        fee_edge_measured=True,
        fee_edge_bps=80,
    )


class StubClient:
    """A chain client that only answers the block number the loop asks for."""

    def __init__(self, head: int = 100) -> None:
        self.head = head

    def block_number(self) -> int:
        return self.head


def make_agent(tmp_path, **kwargs) -> Agent:
    return Agent(
        base=kwargs.pop("base", StubClient()),
        reactive=kwargs.pop("reactive", StubClient()),
        vault=VAULT,
        reactive_address=REACTIVE,
        model=None,
        feature_mean=[],
        feature_std=[],
        history_path=tmp_path / "history.jsonl",
        ledger_path=tmp_path / "cycles.jsonl",
        llm_enabled=False,
        **kwargs,
    )


def prediction() -> dict:
    return {
        "allocation": 0.5,
        "forecastVolBps": 250.0,
        "forecastYieldBps": 400.0,
        "features": {},
        "historyBars": 10,
        "lastBarTs": 1,
    }


def request(cycle_id: int = 7) -> DecisionRequest:
    return DecisionRequest(
        cycle_id=cycle_id,
        price_e18=1_800_000_000_000_000_000_000,
        rate_bps=137,
        vol_bps=100,
        current_lp_share_bps=4200,
        total_value_usd=100_000_000_000,
        requested_at=1_795_800_000,
        block_number=90,
        transaction_hash="0xopen",
    )


def test_a_reverted_receipt_is_recorded_as_reverted_not_as_a_success(tmp_path, monkeypatch):
    agent = make_agent(tmp_path)
    agent.predict = lambda history, lending_rate_bps=None: prediction()
    monkeypatch.setattr(chain_mod, "read_vault_state", lambda *a, **k: vault_state())
    monkeypatch.setattr(chain_mod, "read_reactive_state", lambda *a, **k: reactive_state())
    monkeypatch.setattr(chain_mod, "send_proposal", lambda *a, **k: "0xdead")
    monkeypatch.setattr(
        chain_mod,
        "confirm_proposal",
        lambda *a, **k: (_ for _ in ()).throw(
            ProposalReverted(
                "0xdead",
                {
                    "txHash": "0xdead",
                    "blockNumber": 123,
                    "gasUsed": 21_000,
                    "statusCode": 0,
                    "status": "reverted",
                },
            )
        ),
    )

    with pytest.raises(ProposalReverted):
        agent.handle_cycle(request(), history=[object()])

    entry = agent.entries[0]
    assert entry["posted"]["status"] == "reverted"
    assert entry["posted"]["statusCode"] == 0
    on_disk = [json.loads(line) for line in (tmp_path / "cycles.jsonl").read_text().splitlines()]
    assert on_disk[0]["posted"]["status"] == "reverted"


def test_the_live_rate_and_position_are_read_from_the_vault(tmp_path, monkeypatch):
    agent = make_agent(tmp_path)
    agent.predict = lambda history, lending_rate_bps=None: prediction()
    monkeypatch.setattr(chain_mod, "read_vault_state", lambda *a, **k: vault_state())
    monkeypatch.setattr(chain_mod, "read_reactive_state", lambda *a, **k: reactive_state())
    monkeypatch.setattr(chain_mod, "send_proposal", lambda *a, **k: "0xbeef")
    monkeypatch.setattr(
        chain_mod,
        "confirm_proposal",
        lambda *a, **k: {
            "txHash": "0xbeef",
            "blockNumber": 124,
            "gasUsed": 50_000,
            "statusCode": 1,
            "status": "confirmed",
        },
    )

    captured = {}
    real_decide = listener.decide

    def spy(**kwargs):
        captured.update(kwargs)
        return real_decide(**kwargs)

    monkeypatch.setattr(listener, "decide", spy)
    agent.handle_cycle(request(), history=[object()])

    # The enforcer's mirror says 9999 bps and 300 bps. The vault says 4200 and 137. The
    # decision must be made against the vault, which is the contract that holds the money.
    assert captured["current_lp_share_bps"] == 4200
    assert captured["lending_rate_bps"] == 137.0


def test_recovery_does_not_wait_for_a_verdict_on_a_reverted_proposal(tmp_path):
    agent = make_agent(tmp_path)
    agent.entries = [
        {
            "cycleId": 1,
            "decisionRequestBlock": 50,
            "posted": {"status": "reverted"},
            "chain": {},
        },
        {
            "cycleId": 2,
            "decisionRequestBlock": 60,
            "posted": {"status": "confirmed"},
            "chain": {},
        },
    ]
    reconciled = []
    agent.reconcile = lambda entry, wait_sec=0: reconciled.append(entry["cycleId"])

    agent._recover_unreconciled(0)

    assert reconciled == [2]
    assert agent.rebalance_cursor == 50


def test_a_failed_cycle_does_not_advance_the_cursor(tmp_path, monkeypatch):
    agent = make_agent(tmp_path)
    agent._cached_history = lambda: [object()]
    agent._history_is_fresh = lambda history: True
    agent._is_expired = lambda request: False

    def fail(cycle, history, llm_timeout_sec=10.0):
        raise RuntimeError("node dropped the connection")

    agent.handle_cycle = fail

    calls = {"n": 0}

    def read(*args, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            return [request()]
        raise KeyboardInterrupt

    monkeypatch.setattr(chain_mod, "read_decision_requests", read)
    monkeypatch.setattr(listener.time, "sleep", lambda *_: None)

    with pytest.raises(KeyboardInterrupt):
        agent.run(max_cycles=1, sync_history_each_cycle=False)

    # The cycle was not answered, so the cursor must still point at it. Before the fix the
    # loop moved the cursor to the head first and the cycle disappeared.
    assert agent.base_cursor == 0


def test_history_sync_runs_off_the_proposal_loop(tmp_path, monkeypatch):
    import threading

    agent = make_agent(tmp_path)
    started = threading.Event()
    release = threading.Event()

    def blocking_sync(path, deadline_sec=0):
        started.set()
        release.wait(5)
        return []

    monkeypatch.setattr(listener, "sync_history", blocking_sync)
    agent._maybe_start_sync(force=True)

    assert started.wait(2), "the sync thread never started"
    assert agent._sync_thread.is_alive(), "the sync is running on the caller's thread"
    release.set()
    agent._sync_thread.join(2)
    assert not agent._sync_thread.is_alive()


def test_a_verdict_older_than_the_lasna_lookback_does_not_rewind_the_cursor(tmp_path, monkeypatch):
    """Cycle 207's entry could never be reconciled, and every restart rewound to it.

    On 2 Dec that walk took 22 minutes and cost the live cycle 343.
    """
    now = 1_796_280_000
    monkeypatch.setattr(listener.time, "time", lambda: now)
    agent = make_agent(tmp_path)
    agent.base_cursor = 66_000_000
    agent.rebalance_cursor = 66_000_000
    agent.entries = [
        {
            "cycleId": 207,
            "decisionRequestBlock": 65_684_701,
            "openedAt": now - 3 * 24 * 3600,
            "posted": {"status": "confirmed"},
            "chain": {},
        }
    ]
    reconciled = []
    agent.reconcile = lambda entry, wait_sec=0: reconciled.append(entry["cycleId"])

    agent._recover_unreconciled(45)

    assert reconciled == []
    assert agent.base_cursor == 66_000_000
    assert agent.rebalance_cursor == 66_000_000


def test_a_recent_unreconciled_entry_is_still_recovered(tmp_path, monkeypatch):
    now = 1_796_280_000
    monkeypatch.setattr(listener.time, "time", lambda: now)
    agent = make_agent(tmp_path)
    agent.entries = [
        {
            "cycleId": 405,
            "decisionRequestBlock": 66_759_266,
            "openedAt": now - 1800,
            "posted": {"status": "confirmed"},
            "chain": {},
        }
    ]
    reconciled = []
    agent.reconcile = lambda entry, wait_sec=0: reconciled.append(entry["cycleId"])

    agent._recover_unreconciled(0)

    assert reconciled == [405]
    assert agent.base_cursor == 66_759_256


def test_a_backlog_of_stale_requests_reads_the_freshness_limit_once(tmp_path, monkeypatch):
    agent = make_agent(tmp_path)
    reads = {"n": 0}

    def read_vault(*args, **kwargs):
        reads["n"] += 1
        return vault_state()

    monkeypatch.setattr(chain_mod, "read_vault_state", read_vault)
    stale = [request(cycle_id) for cycle_id in range(208, 308)]
    handled = []
    agent.handle_cycle = lambda req, history, llm_timeout_sec=10.0: handled.append(req.cycle_id)

    completed, answered = agent._answer_requests(stale, [object()], 10.0, 0)

    assert completed and answered == 0
    assert handled == []
    assert reads["n"] == 1
