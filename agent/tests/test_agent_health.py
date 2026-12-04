"""The health check judges the agent by answered cycles on chain, never by the process."""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def load():
    spec = importlib.util.spec_from_file_location("helm_agent_health", REPO_ROOT / "scripts" / "agent-health.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NOW = 1_800_000_000


def test_a_recent_proposal_is_answering_and_the_share_counts_only_asked_cycles():
    m = load()
    s = m.assess((533, NOW - 13 * 60), NOW, asked={530, 531, 532, 533}, answered={531, 532, 533, 999}, down_after_min=45)
    assert s["status"] == "answering" and s["minutesSince"] == 13
    assert (s["answered24h"], s["asked24h"], s["answeredShare24h"]) == (3, 4, 0.75)
    assert " ok agent answering: cycle 533 13 min ago" in m.line(s, NOW)


def test_two_missed_cycles_raise_the_alert():
    m = load()
    s = m.assess((530, NOW - 45 * 60), NOW, asked={530, 531, 532}, answered={530}, down_after_min=45)
    assert s["status"] == "down"
    assert "ALERT agent not answering: no proposal for 45 min (last: cycle 530)" in m.line(s, NOW)


def test_no_proposal_in_the_window_is_down_not_unknown():
    m = load()
    s = m.assess(None, NOW, asked={1, 2}, answered=set(), down_after_min=45)
    assert s["status"] == "down" and s["answeredShare24h"] == 0.0
    assert "no proposal in the window" in m.line(s, NOW)
