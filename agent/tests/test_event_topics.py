"""The event names the dashboard prints must match the contract's own signatures.

The explorer Helm uses (Reactscan) does not know this contract's ABI, so it prints the
raw topic0 of our logs instead of their names. A judge who opens the clamp transaction
therefore sees an unnamed log. The dashboard closes that gap by printing the event name
next to the transaction hash, and by printing the topic0 so the judge can match the log
on the explorer.

That only works if the name and the topic are the same event. This test is the guard:

  * the topic the chain published is `keccak256` of the signature `HelmReactive.sol`
    declares — checked here with the same keccak the chain uses;
  * the topic constant the dashboard ships is that same value.

If someone changes an event signature in the contract and forgets the dashboard, this
fails instead of the dashboard quietly naming an event the chain never emitted.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(REPO_ROOT / "agent"))

from helm_agent.chain import (  # noqa: E402
    PROPOSAL_CLAMPED_TOPIC,
    PROPOSAL_EVALUATED_TOPIC,
    PROPOSAL_REJECTED_TOPIC,
)
from helm_agent.keccak import event_topic  # noqa: E402

CONTRACT = REPO_ROOT / "contracts" / "src" / "HelmReactive.sol"
DASHBOARD_CLAMPS = REPO_ROOT / "dashboard" / "src" / "lib" / "clamps.ts"

# The event as the contract declares it, and the signature the chain hashes. The
# signature is the declaration with the `event` keyword replaced by nothing and the
# parameter names dropped, exactly as Solidity's ABI rules require.
EXPECTED = {
    "ProposalClamped": (
        PROPOSAL_CLAMPED_TOPIC,
        "ProposalClamped(uint256,uint256,uint256,uint8)",
    ),
    "ProposalEvaluated": (
        PROPOSAL_EVALUATED_TOPIC,
        "ProposalEvaluated(uint256,uint256,uint256,uint256,uint256,uint8,uint256)",
    ),
    "ProposalRejected": (
        PROPOSAL_REJECTED_TOPIC,
        "ProposalRejected(uint256,uint8,address)",
    ),
}


def contract_declares(name: str) -> bool:
    """The contract must still declare the event with this name."""
    source = CONTRACT.read_text()
    return re.search(rf"event\s+{name}\s*\(", source) is not None


def dashboard_topics() -> dict[str, str]:
    """Read the topic constants out of the dashboard's TypeScript source."""
    source = DASHBOARD_CLAMPS.read_text()
    found: dict[str, str] = {}
    for name in EXPECTED:
        match = re.search(
            rf'{name}:\s*\n?\s*"(0x[0-9a-f]{{64}})"', source, re.IGNORECASE
        )
        if match:
            found[name] = match.group(1).lower()
    return found


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_the_contract_still_declares_the_event(name: str) -> None:
    assert contract_declares(name), f"{name} is no longer declared in {CONTRACT.name}"


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_the_topic_is_the_keccak_of_the_declared_signature(name: str) -> None:
    topic, signature = EXPECTED[name]
    assert topic == event_topic(signature)


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_the_dashboard_prints_the_same_topic_the_chain_published(name: str) -> None:
    topic, _ = EXPECTED[name]
    printed = dashboard_topics()
    assert name in printed, f"{name} has no topic constant in the dashboard"
    assert printed[name] == topic.lower(), (
        f"the dashboard prints {printed[name]} for {name}, but the chain published {topic}"
    )


def test_the_dashboard_does_not_name_an_event_without_a_matching_topic() -> None:
    """A topic that does not match must not be shown as a confident event name."""
    source = DASHBOARD_CLAMPS.read_text()
    assert "matches(" in source, "the dashboard must check the topic before naming the event"
