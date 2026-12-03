"""The count guard must catch the phrasings that drifted past it.

On 3 December the guard reported success while JUDGES.md still said "248 of 322, in
thirteen windows" and "answered 73 of 74 cycles", SCORING.md said "73 complete cycles out of
322 opened", and SUBMISSION.md said the measured veto "fired eight times" — none of them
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
    for rel in ("docs/CLAIMS.md", "docs/VETOES.md", "docs/EVIDENCE.md", "deployments/outages.json"):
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
                f"the record also shows the {n['unanswered']} cycles it did not, in {words[n['windows']]} windows,",
            ]
        )
        + "\n"
    )
    assert module.main() == 0


def test_a_dated_entry_is_exempt(guard):
    module, doc = guard
    doc.write_text("At the time of this entry, the measured economic veto had fired three times.\n")
    assert module.main() == 0
