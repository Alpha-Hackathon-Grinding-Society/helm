"""The numbers Helm publishes about its own backtest must come from the backtest.

The README, the submission description, the scoring sheet and the claims registry all
carry a table of strategy returns. Those tables are hand-written, so they drift: the
backtest was re-run on a longer, pinned history snapshot and the tables kept the old
numbers for a while — a judge reading -4.26% while `agent/models/metrics.json` said
-4.96% would have been right to stop reading.

This test closes that gap. It parses every markdown table in the repository whose header
mentions a total return, maps each row to the strategy in `agent/models/metrics.json`, and
checks the numbers. It also checks the two headline gaps the README quotes in prose, so
"beats best rate now by 20.70 points" cannot survive a re-run that changes the answer.

The expectations are read from the metrics file, never typed in, so the test holds as the
run changes.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
METRICS_PATH = REPO_ROOT / "agent" / "models" / "metrics.json"
README_PATH = REPO_ROOT / "README.md"

# The label each table row carries, mapped to the key in `metrics.json`.
STRATEGY_KEYS = {
    "helm (model + contract rules)": "model_contract",
    "helm (model alone)": "model",
    "best rate now": "best_rate_now",
    "static 50/50": "static_50_50",
    "all lending": "all_lending",
    "all lp": "all_lp",
}

# Both the ASCII hyphen-minus and the typographic minus appear in these documents.
MINUS = "−"


def load_metrics() -> dict:
    assert METRICS_PATH.exists(), f"{METRICS_PATH} is missing; run the backtest first"
    return json.loads(METRICS_PATH.read_text())


def normalise_label(label: str) -> str:
    """A row label reduced to something comparable: no markdown, no case, tidy spaces."""
    label = label.replace("**", "").replace("*", "").replace("`", "")
    label = label.replace(MINUS, "-").lower()
    label = re.sub(r"\s+", " ", label).strip()
    # `helm (model + contract rules)` and `helm(model + contract rules)` are the same row.
    label = label.replace("( ", "(").replace(" )", ")")
    return label


def parse_percent(cell: str) -> float:
    """A percentage cell as a number: `-4.96%` and `−4.96 %` are both -4.96."""
    text = cell.replace(MINUS, "-").replace("%", "").replace(",", "").replace("$", "")
    text = text.replace("**", "").replace("`", "").strip()
    return float(text)


def parse_money(cell: str) -> float:
    """A money cell as a number: `$3,793` and `$3,792.62` are both about 3793."""
    text = cell.replace(MINUS, "-").replace("$", "").replace(",", "").strip()
    return float(text)


def find_strategy_tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    """Every markdown table in `text` that reports a total return, with its rows."""
    tables: list[tuple[list[str], list[list[str]]]] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines) - 1:
        line = lines[index].strip()
        separator = lines[index + 1].strip()
        if not (line.startswith("|") and separator.startswith("|")):
            index += 1
            continue
        if not re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", separator):
            index += 1
            continue
        header = [cell.strip() for cell in line.strip("|").split("|")]
        if not any("total return" in cell.lower() for cell in header):
            index += 1
            continue
        rows: list[list[str]] = []
        cursor = index + 2
        while cursor < len(lines) and lines[cursor].strip().startswith("|"):
            rows.append([cell.strip() for cell in lines[cursor].strip().strip("|").split("|")])
            cursor += 1
        tables.append((header, rows))
        index = cursor
    return tables


def strategy_tables() -> list[tuple[Path, list[str], list[list[str]]]]:
    """The strategy tables in the documents that publish them."""
    documents = [README_PATH] + sorted((REPO_ROOT / "docs").glob("*.md"))
    found: list[tuple[Path, list[str], list[list[str]]]] = []
    for document in documents:
        if not document.exists():
            continue
        for header, rows in find_strategy_tables(document.read_text()):
            found.append((document, header, rows))
    return found


def column_index(header: list[str], needle: str) -> int | None:
    for index, cell in enumerate(header):
        if needle in cell.lower():
            return index
    return None


def test_the_metrics_file_exists() -> None:
    metrics = load_metrics()
    assert metrics.get("strategies"), "the metrics file has no strategies"


def test_at_least_one_strategy_table_is_published() -> None:
    tables = strategy_tables()
    assert tables, "no document publishes a strategy table, so nothing is being checked"


@pytest.mark.parametrize(
    "document,header,rows",
    strategy_tables(),
    ids=lambda value: str(value) if isinstance(value, Path) else "",
)
def test_every_published_strategy_table_matches_the_metrics(
    document: Path, header: list[str], rows: list[list[str]]
) -> None:
    metrics = load_metrics()
    strategies = metrics["strategies"]

    return_col = column_index(header, "total return")
    drawdown_col = column_index(header, "drawdown")
    trades_col = column_index(header, "trades")
    cost_col = column_index(header, "rebalance cost")
    assert return_col is not None, f"{document}: the table has no total-return column"

    checked = 0
    for row in rows:
        if not row:
            continue
        label = normalise_label(row[0])
        key = STRATEGY_KEYS.get(label)
        if key is None:
            continue
        assert key in strategies, f"{document}: no strategy {key} in the metrics file"
        result = strategies[key]
        checked += 1

        published_return = parse_percent(row[return_col])
        expected_return = result["total_return"] * 100
        assert abs(published_return - expected_return) <= 0.005 + 1e-9, (
            f"{document}: {label} returns {published_return}%, "
            f"the metrics say {expected_return:.2f}%"
        )

        if drawdown_col is not None:
            published_drawdown = parse_percent(row[drawdown_col])
            expected_drawdown = result["max_drawdown"] * 100
            assert abs(published_drawdown - expected_drawdown) <= 0.005 + 1e-9, (
                f"{document}: {label} draws down {published_drawdown}%, "
                f"the metrics say {expected_drawdown:.2f}%"
            )

        if trades_col is not None:
            published_trades = int(parse_percent(row[trades_col]))
            assert published_trades == result["trades"], (
                f"{document}: {label} trades {published_trades} times, "
                f"the metrics say {result['trades']}"
            )

        if cost_col is not None:
            published_cost = parse_money(row[cost_col])
            expected_cost = result["rebalance_cost"]
            # The documents round the cost to whole dollars; allow half a dollar.
            assert abs(published_cost - expected_cost) <= 0.5, (
                f"{document}: {label} pays {published_cost} in rebalancing, "
                f"the metrics say {expected_cost:.2f}"
            )

    assert checked, f"{document}: the table has no rows this test recognises"


def test_the_readme_quotes_the_headline_gaps_from_the_metrics() -> None:
    """The two numbers the README states in prose must be the ones the run produced."""
    metrics = load_metrics()
    strategies = metrics["strategies"]
    deployed = strategies["model_contract"]
    best = strategies["best_rate_now"]
    lending = strategies["all_lending"]

    readme = README_PATH.read_text().replace(MINUS, "-")

    beats_best = (deployed["total_return"] - best["total_return"]) * 100
    assert re.search(
        rf"beats\s+\"best rate now\"\s+by\s+{beats_best:.2f}\s+points", readme
    ), f"the README does not quote the {beats_best:.2f}-point gap against best rate now"

    loses_lending = (lending["total_return"] - deployed["total_return"]) * 100
    assert re.search(
        rf"loses\s+to\s+\"all lending\"\s+by\s+{loses_lending:.2f}\s+points", readme
    ), f"the README does not quote the {loses_lending:.2f}-point gap against all lending"


def test_the_readme_does_not_publish_a_stale_generated_number() -> None:
    """The old run's numbers must be gone from the README, not just corrected in place."""
    readme = README_PATH.read_text()
    stale = ["-4.26%", "-19.18%", "14.91 points", "4.43 points", "6694 bars"]
    for value in stale:
        assert value not in readme, f"the README still quotes {value} from the previous run"


def test_the_evaluation_window_matches_the_market_move_the_documents_quote() -> None:
    """The market move is a published number too, and it used to be typed into prose.

    The dashboard said "the price fell 22.41%" long after the backtest had been re-run on
    a longer snapshot. The metrics file now carries the evaluation window, so this test
    checks both that the arithmetic is right and that the documents quote it.
    """
    metrics = load_metrics()
    window = metrics.get("evaluationWindow")
    assert window, "the metrics file has no evaluationWindow; the dashboard cannot read it"
    assert window["priceStart"] > 0 and window["priceEnd"] > 0
    assert window["endTs"] > window["startTs"]

    expected = (window["priceEnd"] / window["priceStart"] - 1.0) * 100
    assert abs(window["priceChange"] * 100 - expected) <= 1e-6, (
        "the evaluation window's priceChange is not its own price ratio"
    )
    quoted = f"{abs(expected):.2f}%"
    for path in (
        README_PATH,
        REPO_ROOT / "docs" / "BRIEF.md",
        REPO_ROOT / "docs" / "DEMO-SCRIPT.md",
    ):
        text = path.read_text().replace(MINUS, "-")
        assert quoted in text, (
            f"{path} does not quote the {quoted} market move the metrics file records"
        )
