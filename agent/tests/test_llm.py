"""The explanation layer's failure paths, driven by a fake `kpass` binary.

The live failure these pin: from cycle 196 the Kite Passport weekly allowance was spent,
`kpass` exited 6 with its reason on stdout, and the ledger recorded only `exit 6`.
"""

import json
import stat
import time

import pytest

from helm_agent import llm

REFUSAL = {
    "details": {
        "reason": "period_remaining",
        "remaining": "0.000009",
        "requested": "0.002",
        "reset_at": "2999-12-07T03:13:22Z",
    },
    "error": "recurring budget exhausted; wait for its reset",
    "error_code": "recurring_budget_exhausted",
    "status": "error",
}

SUCCESS = {
    "payment": {
        "amount": "7307",
        "payment_response": {"transaction": "0xabc"},
        "response_body": json.dumps(
            {"content": [{"type": "text", "text": "The model asked for 62%; the contract vetoed it."}]}
        ),
    }
}


@pytest.fixture(autouse=True)
def _fresh_budget_state():
    llm._reset_budget_block()
    yield
    llm._reset_budget_block()


def fake_kpass(tmp_path, monkeypatch, stdout: dict, code: int):
    """A kpass that prints `stdout`, exits `code`, and counts its calls and arguments."""
    calls = tmp_path / "calls"
    script = tmp_path / "kpass"
    script.write_text(
        "#!/bin/sh\n"
        f'echo "CALL $*" | tr "\\n" " " >> "{calls}"; echo >> "{calls}"\n'
        f"cat <<'EOF'\n{json.dumps(stdout)}\nEOF\n"
        f"exit {code}\n"
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setattr(llm, "_kpass_binary", lambda: str(script))
    return calls


def explain():
    return llm.explain({"cycleId": 405}, {}, fallback_text="template text", timeout_sec=10)


def test_spent_allowance_is_recorded_by_name_not_exit_code(tmp_path, monkeypatch):
    fake_kpass(tmp_path, monkeypatch, REFUSAL, 6)
    result = explain()
    assert result.source == "template"
    assert result.text == "template text"
    assert result.error.startswith("allowance spent")
    assert "resets 2999-12-07T03:13:22Z" in result.error
    assert "exit 6" not in result.error


def test_after_a_budget_refusal_no_call_is_made_for_a_while(tmp_path, monkeypatch):
    calls = fake_kpass(tmp_path, monkeypatch, REFUSAL, 6)
    explain()
    second = explain()
    assert calls.read_text().count("CALL ") == 1
    assert second.error.startswith("allowance spent")
    assert second.latency_ms == 0


def test_the_block_lifts_once_the_reset_time_passes(tmp_path, monkeypatch):
    calls = fake_kpass(tmp_path, monkeypatch, REFUSAL, 6)
    explain()
    monkeypatch.setattr(llm, "_budget_blocked_until", time.time() - 1)
    explain()
    assert calls.read_text().count("CALL ") == 2


def test_other_errors_are_named_and_not_remembered(tmp_path, monkeypatch):
    calls = fake_kpass(
        tmp_path, monkeypatch, {"error": "Network error: TLS handshake timeout", "status": "error"}, 1
    )
    first = explain()
    explain()
    assert first.error == "Network error: TLS handshake timeout"
    assert calls.read_text().count("CALL ") == 2


def test_the_cli_never_opens_a_browser(tmp_path, monkeypatch):
    calls = fake_kpass(tmp_path, monkeypatch, SUCCESS, 0)
    result = explain()
    assert result.source == "llm"
    assert result.payment_tx == "0xabc"
    assert "--no-interactive" in calls.read_text()


def test_a_raised_allowance_is_picked_up_before_the_reset(tmp_path, monkeypatch):
    """The owner raised the allowance on 3 Dec; a block until 7 Dec would have ignored it."""
    fake_kpass(tmp_path, monkeypatch, REFUSAL, 6)
    explain()
    assert llm._budget_blocked_until <= time.time() + llm.BUDGET_RECHECK_SEC + 1
    fake_kpass(tmp_path, monkeypatch, SUCCESS, 0)
    monkeypatch.setattr(llm, "_budget_blocked_until", time.time() - 1)
    assert explain().source == "llm"
