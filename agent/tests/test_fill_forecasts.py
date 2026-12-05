"""scripts/fill-forecasts.py writes the forecast figures from the grading files, and nothing else."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def load():
    spec = importlib.util.spec_from_file_location("helm_fill_forecasts", REPO_ROOT / "scripts" / "fill-forecasts.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_prose_figures_are_filled_and_the_punctuation_kept(tmp_path):
    """On 5 December the first version's number pattern took the comma after a figure with it:
    "EWMA 9310.9, fee yield" became "EWMA 9310.9 fee yield"."""
    module = load()
    grading = json.loads((REPO_ROOT / "docs" / "FORECAST-GRADING.json").read_text())
    v, y = grading["volMaeBps"], grading["yieldMaeBps"]
    doc = tmp_path / "DOC.md"
    doc.write_text("error volatility 1.0 bps against last value 2.0 and EWMA 3.0, "
                   "fee yield 4.0 bps against last value 5.0 and EWMA 6.0; the end.\n")
    module.DOCS = [doc]
    assert module.main() == 0
    assert doc.read_text() == (
        f"error volatility {v['model']:.1f} bps against last value {v['last']:.1f} and EWMA {v['ewma']:.1f}, "
        f"fee yield {y['model']:.1f} bps against last value {y['last']:.1f} and EWMA {y['ewma']:.1f}; the end.\n"
    )
    before = doc.read_text()
    assert module.main() == 0
    assert doc.read_text() == before
