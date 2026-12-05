"""The count guard must catch the phrasings that drifted past it.

On 3 December the guard reported success while the judge guide still said "248 of 322, in
thirteen windows" and "answered 73 of 74 cycles", the scorecard said "73 complete cycles out of
322 opened", and the submission text said the measured veto "fired eight times" — none of them
matched a pattern. These tests run `scripts/check-claims.py` against the real registry and
records with a document made of exactly those sentences, and require it to fail on the stale
text and pass on the current one.
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]


def load_guard():
    spec = importlib.util.spec_from_file_location("helm_check_claims", REPO_ROOT / "scripts" / "check-claims.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["helm_check_claims"] = module
    spec.loader.exec_module(module)
    return module


def registry(name: str) -> int:
    text = (REPO_ROOT / "docs" / "CLAIMS.md").read_text()
    return int(re.search(r"^\| " + re.escape(name) + r"[^|]*\| \*\*(\d+)\*\*", text, re.MULTILINE).group(1))


@pytest.fixture()
def guard(tmp_path, monkeypatch):
    for rel in ("docs/CLAIMS.md", "docs/VETOES.md", "docs/EVIDENCE.md", "deployments/outages.json", "deployments/v1-frozen.json", "deployments/base-sepolia.json", "deployments/scenarios.json", "docs/FORECAST-GRADING.json", "docs/FORECAST-SIGNIFICANCE.json", "agent/ledger/chain-events.jsonl"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO_ROOT / rel, tmp_path / rel)
    module = load_guard()
    monkeypatch.setattr(module, "ROOT", tmp_path)
    doc = tmp_path / "DOC.md"
    monkeypatch.setattr(module, "DOCS", [doc])
    return module, doc


def current_numbers() -> dict[str, int]:
    cycles = registry("Cycles opened on chain")
    unanswered = registry("Cycles written off unanswered")
    vetoes = (REPO_ROOT / "docs" / "VETOES.md").read_text()
    evidence = (REPO_ROOT / "docs" / "EVIDENCE.md").read_text()
    windows = len(json.loads((REPO_ROOT / "deployments" / "outages.json").read_text())["windows"])
    windows += int(re.search(r"(\d+) window\(s\) have no recorded cause", evidence).group(1))
    return {
        "cycles": cycles,
        "full": registry("Full cycles"),
        "unanswered": unanswered,
        "answered": registry("Cycles the agent answered and logged"),
        "open": cycles - unanswered,
        "measured": int(re.search(r"On an edge the contract had measured:\*\* (\d+)", vetoes).group(1)),
        "windows": windows,
    }


STALE = [
    "The current run has 73 complete cycles out of 322 opened.",
    "Outside those windows the loop answered 73 of 74 cycles.",
    "The measured economic veto fired eight times, on fee samples.",
    "the record also shows the 248 cycles it did not, in thirteen windows,",
    # Found in the submission text by the 5 December sweep; no rule read these forms.
    "the record contains 567 cycles opened on chain, 160 of them complete cycles.",
    "567 cycles opened on Reactive Lasna, of which 160 are complete cycles.",
    "The veto is exercised on both paths: 121 of 97 vetoes on a measured edge.",
    "The median open-to-proposal latency is 51 s.",
    "There are 4 rebalances that moved test funds, of which 3 opened a liquidity position.",
    "Twenty-five moves were made by the operator.",
    "two 25,000 USD and 21 labelled 10 USD market-maker swaps",
]


@pytest.mark.parametrize("sentence", STALE)
def test_each_phrasing_that_slipped_through_now_fails(guard, sentence, capsys):
    module, doc = guard
    doc.write_text(sentence + "\n")
    assert module.main() == 1, sentence
    assert "DOC.md:1" in capsys.readouterr().err


def test_the_same_sentences_with_current_numbers_pass(guard):
    module, doc = guard
    n = current_numbers()
    words = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
    doc.write_text(
        "\n".join(
            [
                f"The current run has {n['full']} complete cycles out of {n['cycles']} opened.",
                f"Outside those windows the loop answered {n['answered']} of {n['open']} cycles.",
                f"The measured economic veto fired {n['measured']} times, on fee samples.",
                f"the record also shows the {n['unanswered']} cycles it did not, in {words[n['windows']] if n['windows'] < len(words) else n['windows']} windows,",
            ]
        )
        + "\n"
    )
    assert module.main() == 0


def test_a_keyword_no_longer_exempts_a_stale_count(guard):
    """'at the time', 'historical' and 'v1' used to skip the line; now only the marker does."""
    module, doc = guard
    for sentence in (
        "At the time of this entry, the measured economic veto fired three times.",
        "Historical note: 46 Foundry tests at the time.",
        "The v1 run is history; this run has 73 complete cycles out of 322 opened.",
    ):
        doc.write_text(sentence + "\n")
        assert module.main() == 1, sentence


def test_a_stale_number_on_a_v1_line_fails(guard, capsys):
    module, doc = guard
    doc.write_text("| Cycles opened on chain | 806 (v1) |\n")
    assert module.main() == 1
    assert "'806' on a (v1) line" in capsys.readouterr().err


def test_v1_lines_pass_with_frozen_values_only(guard):
    module, doc = guard
    doc.write_text(
        "(v1) 634 of those cycles were written off unanswered, and the longest run was 586 consecutive "
        "cycles (182–767, 17–24 Nov 2026), vault `0x9ED8…`.\n"
        "The v1 vault's reported peak of $126,853.75 (v1) came from a scripted mock price shock.\n"
    )
    assert module.main() == 0


def test_a_link_to_a_retired_deployment_fails(guard, capsys):
    """The dashboard moved to a new Vercel project on 3 December; the old host must not survive."""
    module, doc = guard
    doc.write_text("| Live dashboard | <https://helm-dashboard-six.vercel.app> |\n")
    assert module.main() == 1
    assert "links helm-dashboard-six.vercel.app" in capsys.readouterr().err
    live = json.loads((REPO_ROOT / "deployments" / "base-sepolia.json").read_text())["dashboardUrl"]
    doc.write_text(f"| Live dashboard | <{live}> |\n")
    assert module.main() == 0


def test_a_forecast_error_that_disagrees_with_the_regrade_fails(guard, capsys):
    """Forecast skill is quoted only from the off-chain re-grade, and must match it."""
    module, doc = guard
    grading = json.loads((REPO_ROOT / "docs" / "FORECAST-GRADING.json").read_text())
    v = grading["volMaeBps"]
    doc.write_text(f"| Next-hour volatility, annualised | {v['model']:.1f} | {v['last']:.1f} | {v['ewma']:.1f} |\n")
    assert module.main() == 0
    doc.write_text(f"| Next-hour volatility, annualised | {v['model'] - 500:.1f} | {v['last']:.1f} | {v['ewma']:.1f} |\n")
    assert module.main() == 1
    assert "model error" in capsys.readouterr().err
    doc.write_text(f"{grading['gradedOnChain'] + 1} forecasts graded on chain\n")
    assert module.main() == 1
    # The prose form in "What's real vs simplified" is held to the same figures.
    y = grading["yieldMaeBps"]
    doc.write_text(f"fee yield {y['model']:.1f} bps against last value {y['last']:.1f} and EWMA {y['ewma']:.1f}\n")
    assert module.main() == 0
    doc.write_text(f"fee yield {y['model']:.1f} bps against last value {y['last'] + 300:.1f} and EWMA {y['ewma']:.1f}\n")
    assert module.main() == 1
    assert "last error" in capsys.readouterr().err


def test_a_stale_test_badge_fails(guard, capsys):
    """The README's shields badge carries the total test count; it must match the registry."""
    module, doc = guard
    total = sum(registry(label) for label in ("Foundry tests passing", "Python tests passing", "Dashboard tests passing"))
    doc.write_text(f"![tests](https://img.shields.io/badge/tests-{total}%20passing-2FA46A)\n")
    assert module.main() == 0
    doc.write_text(f"![tests](https://img.shields.io/badge/tests-{total - 1}%20passing-2FA46A)\n")
    assert module.main() == 1
    assert "tests_total" in capsys.readouterr().err


def test_forecast_skill_must_be_stated_as_the_test_decides(guard, capsys):
    """'Beats' is rejected; the README and VERIFY.md must carry the tested sentence."""
    module, doc = guard
    significance = json.loads((REPO_ROOT / "docs" / "FORECAST-SIGNIFICANCE.json").read_text())
    n = next(iter(significance["results"].values()))["n"]
    sentence = f"comparable to simple baselines on {n} live forecasts; the difference is not statistically significant"
    assert not significance["allLower"], "this test is written for the committed, non-significant result"
    doc.write_text(f"Forecast skill: {sentence}.\n")
    assert module.main() == 0
    doc.write_text(f"Forecast skill: {sentence}. The model beats both baselines.\n")
    assert module.main() == 1
    assert "beats both baselines" in capsys.readouterr().err
    readme = doc.parent / "README.md"
    readme.write_text("The model is good.\n")
    module.DOCS.append(readme)
    assert module.main() == 1
    assert "does not state forecast skill" in capsys.readouterr().err


def test_the_frozen_v1_file_is_derived_from_the_v1_record():
    import subprocess

    result = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "freeze-v1.py"), "--check"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr


def test_uptime_is_never_called_continuous_and_the_post_fix_share_never_stands_alone(guard, capsys):
    """'Continuous' and a '24-hour run' are rejected; 'the last 24 hours' is a window and passes.
    A post-fix share must sit beside the whole-run share, both as docs/UPTIME.json has them."""
    module, doc = guard
    doc.write_text("The agent answered 10 of 79 cycles in the last 24 hours.\n")
    assert module.main() == 0
    doc.write_text("The agent ran continuously for 24 hours.\n")
    assert module.main() == 1
    err = capsys.readouterr().err
    assert "'continuously'" in err and "'24 hours'" in err
    (module.ROOT / "docs" / "UPTIME.json").write_text(json.dumps({
        "wholeRun": {"cycles": 572, "answered": 196, "share": 0.3427},
        "sinceFix": {"cycles": 40, "answered": 39, "share": 0.975},
        "fix": {"fixCycle": 537},
        "missedByKind": {"host": 222, "error": 142, "declined": 7, "undiagnosed": 4},
    }))
    pair = "answered 196 of 572 cycles over the whole run (34%); 39 of 40 since the host fix at cycle 537 (98%)"
    doc.write_text(f"The agent {pair}.\n")
    assert module.main() == 0
    doc.write_text("Missed: 222 host gap (agent suspended), 142 agent error, 7 agent chose not to act, 5 undiagnosed.\n")
    assert module.main() == 1
    assert "'5 undiagnosed' says 5, docs/UPTIME.json missedByKind.undiagnosed is 4" in capsys.readouterr().err
    doc.write_text("It answered 39 of 40 cycles since the host fix (98%).\n")
    assert module.main() == 1
    assert "whole-run and post-fix pair" in capsys.readouterr().err
    readme = doc.parent / "README.md"
    readme.write_text("No uptime here.\n")
    module.DOCS[:] = [readme]
    module.main()
    assert "does not state the uptime headline" in capsys.readouterr().err


def test_the_ledger_snapshot_must_be_its_metadata_and_agree_with_the_chain(guard, capsys):
    import hashlib

    module, doc = guard
    doc.write_text("Nothing to count.\n")
    chain = [json.loads(line) for line in (module.ROOT / "agent" / "ledger" / "chain-events.jsonl").read_text().splitlines() if line.strip()]
    posted = sorted(r["cycleId"] for r in chain if isinstance(r.get("cycleId"), int) and r.get("posted"))
    snap = module.ROOT / "agent" / "ledger" / "snapshots"
    snap.mkdir(parents=True)
    body = "".join(json.dumps({"cycleId": c}) + "\n" for c in posted)
    (snap / "cycles-v2.snapshot.jsonl").write_text(body)
    # The committed snapshot's moment: the forecast files carry its label, and must match it.
    taken = json.loads((REPO_ROOT / "agent" / "ledger" / "snapshots" / "snapshot.json").read_text())["takenAt"]
    meta = {"takenAt": taken, "rows": len(posted), "cycles": {"from": posted[0], "to": posted[-1]},
            "files": {"cycles-v2.snapshot.jsonl": hashlib.sha256(body.encode()).hexdigest()}}
    (snap / "snapshot.json").write_text(json.dumps(meta))
    hhmm, day = taken[11:16], int(taken[8:10])
    doc.write_text(f"Written from the ledger snapshot: cycles {posted[0]}–{posted[-1]}, taken {hhmm} UTC on {day} December 2026.\n")
    assert module.main() == 0
    doc.write_text(f"Written from the ledger snapshot: cycles {posted[0]}–{posted[-1]}, taken 23:59 UTC on {day} December 2026.\n")
    assert module.main() == 1
    assert "is not the committed snapshot's" in capsys.readouterr().err
    body = "".join(json.dumps({"cycleId": c}) + "\n" for c in posted[:-2] + [posted[-1]])  # one answered cycle dropped
    (snap / "cycles-v2.snapshot.jsonl").write_text(body)
    assert module.main() == 1
    err = capsys.readouterr().err
    assert "digest" in err and "ledger snapshot and chain record disagree" in err


def test_a_registry_table_row_with_a_stale_value_fails(guard, capsys):
    """On 5 December the README's run table said '| Cycles opened on chain | **536** |' while the
    registry said 550, and no phrase pattern read the table form."""
    module, doc = guard
    cycles = registry("Cycles opened on chain")
    doc.write_text(f"| Cycles opened on chain | **{cycles - 14}** |\n")
    assert module.main() == 1
    assert "Cycles opened on chain" in capsys.readouterr().err
    doc.write_text(f"| Cycles opened on chain | **{cycles}** |\n")
    assert module.main() == 0


def test_a_stale_graded_forecast_count_fails(guard, capsys):
    """On 5 December the README said '141 forecasts graded on chain' while the committed chain
    record held 185: the count was checked only against a grading file nothing regenerated.
    Every phrasing is now held to the registry row, which counts the record's ForecastGraded events."""
    module, doc = guard
    graded, regraded = registry("Forecasts graded on chain"), registry("Forecasts re-graded off chain")
    for stale in (
        "The record holds 141 forecasts graded on chain.",
        "141 graded forecasts.",
        "The enforcer graded 141 forecasts on chain.",
        "(141 `ForecastGraded` events)",
        f"It re-grades the {regraded - 46} cycles whose next hour is known.",
    ):
        doc.write_text(stale + "\n")
        assert module.main() == 1, stale
        assert "registry" in capsys.readouterr().err
    doc.write_text(f"The record holds {graded} forecasts graded on chain; it re-grades the {regraded} cycles.\n")
    assert module.main() == 0


def test_a_grading_file_from_an_older_record_fails(guard, capsys):
    """The grading file must describe the registry's chain record, with the snapshot's label."""
    module, doc = guard
    doc.write_text("Nothing to count.\n")
    path = module.ROOT / "docs" / "FORECAST-GRADING.json"
    grading = json.loads(path.read_text())
    grading["gradedOnChain"] = 141
    path.write_text(json.dumps(grading))
    assert module.main() == 1
    assert "docs/FORECAST-GRADING.json: gradedOnChain is 141" in capsys.readouterr().err


def test_the_late_answers_are_stated_as_the_uptime_report_has_them(guard, capsys):
    """The answered count includes proposals refused after their cycle expired; any document
    that mentions them, and README and VERIFY always, quotes docs/UPTIME.md's sentence."""
    module, doc = guard
    for name in ("UPTIME.json", "UPTIME.md"):
        shutil.copy(REPO_ROOT / "docs" / name, module.ROOT / "docs" / name)
    uptime = json.loads((module.ROOT / "docs" / "UPTIME.json").read_text())
    sentence = next(l for l in (module.ROOT / "docs" / "UPTIME.md").read_text().splitlines() if "reached the contract" in l)
    assert len(uptime["lateAnswers"]) == int(sentence.split()[0])
    doc.write_text(f"Answered cycles. {sentence}\n")
    assert module.main() == 0
    doc.write_text(sentence.replace(f"{len(uptime['lateAnswers'])} of the", "3 of the", 1) + "\n")
    assert module.main() == 1
    assert "must state the late answers as docs/UPTIME.md does" in capsys.readouterr().err


def test_a_benchmark_provenance_figure_that_disagrees_with_the_backtest_fails(guard, capsys):
    """The labels say which bars -13.78% and -13.91% come from; each must be the backtest's own."""
    module, _ = guard
    (module.ROOT / "agent" / "models").mkdir(parents=True, exist_ok=True)
    shutil.copy(REPO_ROOT / "agent" / "models" / "metrics.json", module.ROOT / "agent" / "models" / "metrics.json")
    bench = module.ROOT / "docs" / "BENCHMARK.md"
    text = (REPO_ROOT / "docs" / "BENCHMARK.md").read_text()
    bench.write_text(text)
    assert module.main() == 0
    bench.write_text(text.replace("The -13.91% in the strategy tables", "The -13.78% in the strategy tables", 1))
    assert module.main() == 1
    assert "the strategies' LP price factor says -13.78, agent/models/metrics.json gives -13.91" in capsys.readouterr().err
