"""The /policy rule links are only worth showing if the gate would catch a wrong one."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("verify_receipts", ROOT / "scripts" / "verify-receipts.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)
RULES = json.loads((ROOT / "dashboard" / "src" / "lib" / "rules-fired.json").read_text())["rules"]


def receipts_as_recorded(mutate=None):
    """A fake chain that answers every linked hash exactly as the page records it."""
    by_hash = {}
    for rule in RULES:
        for link in rule["links"]:
            receipt = {
                "status": "0x1",
                "blockNumber": hex(link["blockNumber"]),
                "logs": [{"address": link["emitter"], "topics": [link["topic0"]]}],
            }
            if mutate:
                mutate(link, receipt)
            by_hash[link["txHash"]] = receipt

    def fake(url, method, params, attempts=4):
        assert method == "eth_getTransactionReceipt"
        return by_hash.get(params[0])

    return fake


def test_every_rule_has_a_link_and_the_four_rules_are_covered():
    assert {rule["flag"] for rule in RULES} == {"LP_ABOVE_MAX", "ECONOMIC_VETO", "STALE", "VOLATILITY_EXIT"}
    assert all(rule["links"] for rule in RULES)


def test_a_chain_that_matches_passes(monkeypatch):
    monkeypatch.setattr(verify, "rpc_call", receipts_as_recorded())
    assert verify.check_rule_links({"base": "b", "reactive": "r"}) == []


def test_a_wrong_event_a_wrong_block_or_a_failed_tx_is_caught(monkeypatch):
    def wrong_topic(link, receipt):
        if link["event"] == "ProposalRejected":
            receipt["logs"][0]["topics"] = ["0x" + "00" * 32]

    def wrong_block(link, receipt):
        if link["event"] == "AutonomousExit":
            receipt["blockNumber"] = hex(link["blockNumber"] + 1)

    def reverted(link, receipt):
        if link["event"] == "Rebalanced":
            receipt["status"] = "0x0"

    for mutate, expect in ((wrong_topic, "no ProposalRejected log"), (wrong_block, "mined at"), (reverted, "not mined successfully")):
        monkeypatch.setattr(verify, "rpc_call", receipts_as_recorded(mutate))
        failures = verify.check_rule_links({"base": "b", "reactive": "r"})
        assert failures and all(expect in failure for failure in failures), failures
