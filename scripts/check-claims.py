#!/usr/bin/env python3
"""Fail when a published count drifts away from the generated claims registry.

`docs/CLAIMS.md` is generated from the artifacts. The prose that quotes it — the README,
VERIFY.md and the product docs — is written by hand, and hand-written counts go stale. This script reads the canonical values out of
`docs/CLAIMS.md` and checks every number in a known count phrase against them.

It is deliberately narrow: it checks the quantities that have actually drifted in review
(cycles, full cycles, clamps, vetoes, refusals, rebalances, exits, unanswered cycles and
test counts), not every digit in the repository. Historical v1 figures are exempt when
the line says it is talking about v1, the previous deployment or the first run.

Exit 0 when every phrase agrees with the registry, exit 1 with each disagreement.

Usage:
    scripts/check-claims.py

Documents kept outside the repository (the operator's private notes) can be checked with the
same rules by listing them, colon-separated, in HELM_CLAIMS_EXTRA. A fresh clone needs none.
"""
from __future__ import annotations

import json
import os
import re
from urllib.parse import urlparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "docs" / "CLAIMS.md"
DOCS = [
    ROOT / "README.md",
    ROOT / "VERIFY.md",
    ROOT / "docs" / "ARCHITECTURE.md",
    ROOT / "docs" / "SECURITY.md",
    ROOT / "docs" / "DEPLOYMENTS.md",
    # Generated, but read like any other document: their counts and label must be the registry's.
    ROOT / "docs" / "FORECAST-GRADING.md",
    ROOT / "docs" / "FORECAST-SIGNIFICANCE.md",
    ROOT / "docs" / "BENCHMARK.md",
] + [Path(extra) for extra in os.environ.get("HELM_CLAIMS_EXTRA", "").split(":") if extra]
# The documents that must state the headline facts in full (uptime pair, snapshot label,
# forecast-skill sentence). SUBMISSION.md qualifies only when it is passed in HELM_CLAIMS_EXTRA.
HEADLINE_DOCS = ("README.md", "VERIFY.md", "SUBMISSION.md")


def relname(path: Path) -> str:
    """A repository-relative name, or the full path for a document kept outside it."""
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)

# A line describes the finished v1 run only if it carries this exact marker. There is no
# keyword skip: a line that mentions "v1", "historical" or "at the time" without the marker
# is checked like any other, and a marked line is checked against the frozen v1 values.
HISTORICAL_MARKER = "(v1)"
V1_FROZEN = ROOT / "deployments" / "v1-frozen.json"


def frozen_v1_numbers() -> set[float]:
    """Every number the v1 record supports: counts, block ranges, dates, limits, the peak."""
    found: set[float] = set()

    def walk(node) -> None:
        if isinstance(node, dict):
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
        elif isinstance(node, (int, float)) and not isinstance(node, bool):
            found.add(float(node))

    walk(json.loads(V1_FROZEN.read_text()))
    return found


def numbers_on(line: str) -> list[str]:
    """The numbers a reader sees on a line, with hashes, addresses, links and the marker removed."""
    text = line.replace(HISTORICAL_MARKER, " ")
    text = re.sub(r"\]\([^)]*\)", "]", text)  # link targets
    text = re.sub(r"0x[0-9a-fA-F]+(?:…[0-9a-fA-F]*)?", " ", text)  # hashes and addresses
    text = re.sub(r"\bv\d\b", " ", text)  # the deployment names v1 and v2
    return re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", text)


def registry_value(text: str, label: str) -> int:
    match = re.search(
        r"^\| " + re.escape(label) + r"[^|]*\| \*\*(\d+)\*\*", text, re.MULTILINE
    )
    if not match:
        raise SystemExit(f"claims registry has no row for {label!r}")
    return int(match.group(1))


def main() -> int:
    registry = REGISTRY.read_text()
    canonical = {
        "cycles": registry_value(registry, "Cycles opened on chain"),
        "full": registry_value(registry, "Full cycles (opened → asked → proposed → judged → result)"),
        "clamped": registry_value(registry, "Proposals clamped by the contract"),
        "veto": registry_value(registry, "Proposals stopped by the economic veto"),
        "refused": registry_value(registry, "Proposals refused before execution"),
        "rebalanced": registry_value(registry, "Rebalances that moved funds"),
        "exits": registry_value(registry, "Autonomous exits (contract acted with no proposal)"),
        "unanswered": registry_value(registry, "Cycles written off unanswered"),
        "answered": registry_value(registry, "Cycles the agent answered and logged"),
        "llm_explained": registry_value(registry, "Answered cycles explained by the language model"),
        "foundry": registry_value(registry, "Foundry tests passing"),
        "python": registry_value(registry, "Python tests passing"),
        "dashboard": registry_value(registry, "Dashboard tests passing"),
        "graded": registry_value(registry, "Forecasts graded on chain"),
        "moved_lp": registry_value(registry, "Rebalances that opened a liquidity position"),
        "scenarios": registry_value(registry, "Scripted scenarios recorded"),
        "regraded": registry_value(registry, "Forecasts re-graded off chain"),
    }

    # (pattern, {group name: canonical key}). Group names keep "248 of 317" unambiguous.
    patterns = [
        (r"(\d+) cycles opened", {"1": "cycles"}),
        (r"\*\*(\d+) cycles\*\*", {"1": "cycles"}),
        (r"current deployment contains (\d+) cycles", {"1": "cycles"}),
        (r"(\d+) (?:complete|full) cycles", {"1": "full"}),
        (r"\*\*(\d+) complete\*\*", {"1": "full"}),
        (r"(\d+) proposals? clamped", {"1": "clamped"}),
        (r"(\d+) proposals? stopped by the economic veto", {"1": "veto"}),
        (r"(\d+) proposals? refused", {"1": "refused"}),
        (r"(\d+) rebalances? that moved", {"1": "rebalanced"}),
        (r"(?<!Cycle )\b(\d+) autonomous exits?", {"1": "exits"}),
        (r"(?<!of )\b(\d+) cycles were written off", {"1": "unanswered"}),
        (r"(?<!of )\b(\d+) cycles written off", {"1": "unanswered"}),
        (r"\b(\d+) of (\d+) cycles were written off", {"1": "unanswered", "2": "cycles"}),
        (r"answered \*\*(\d+) of (\d+)\*\* cycles(?! over the whole run| in the last 24 hours)", {"1": "answered", "2": "answered_open"}),
        (r"completion rate is \*\*(\d+) of (\d+)", {"1": "answered", "2": "cycles"}),
        (r"(\d+) Foundry tests", {"1": "foundry"}),
        (r"(\d+) Python tests", {"1": "python"}),
        (r"(\d+) dashboard tests", {"1": "dashboard"}),
        # The same counts appear in prose and in shell-comment form. These were the
        # phrasings the guard missed while it reported success: "118 passing Python
        # tests", "pytest passes 118", and the bare "# 118 tests" beside the command.
        (r"(\d+) passing Foundry tests", {"1": "foundry"}),
        (r"(\d+) passing Python tests", {"1": "python"}),
        (r"(\d+) passing dashboard tests", {"1": "dashboard"}),
        (r"pytest passes (\d+)", {"1": "python"}),
        (r"pytest[^\n]*#\s*(\d+) tests", {"1": "python"}),
        (r"npm test[^\n]*#\s*(\d+) tests", {"1": "dashboard"}),
        (r"forge test[^\n]*#\s*(\d+) tests", {"1": "foundry"}),
        # Phrasings that drifted past the guard on 3 December: "73 complete cycles out of
        # 322 opened", "248 of 322, in thirteen windows", "answered 73 of 74 cycles".
        (r"(\d+) (?:complete|full) cycles out of (\d+)", {"1": "full", "2": "cycles"}),
        (r"answered \*{0,2}(\d+) of (\d+)\*{0,2} cycles(?! over the whole run| in the last 24 hours)", {"1": "answered", "2": "answered_open"}),
        (r"(\d+) cycles written off unanswered", {"1": "unanswered"}),
        (r"(\d+) tests across three suites", {"1": "tests_total"}),
        (r"badge/tests-(\d+)%20passing", {"1": "tests_total"}),
        (r"(\d+) of (\d+) answered cycles (?:had|have|carry) an explanation from the language model",
         {"1": "llm_explained", "2": "answered"}),
        # Short forms in tables: "56 Foundry, 147 Python, 43 dashboard tests", "**147 Python**".
        (r"\b(\d+)\*{0,2} Foundry\b(?! tests)", {"1": "foundry"}),
        (r"\b(\d+)\*{0,2} Python\b(?! tests)", {"1": "python"}),
        (r"\b(\d+)\*{0,2} dashboard\b(?! tests)", {"1": "dashboard"}),
        # Graded forecasts. "141 forecasts graded on chain" stood in the README on 5 December
        # while the chain record held 185: the count was checked only against the grading file,
        # and nothing regenerated that file. Every phrasing is now held to the registry, which
        # counts the ForecastGraded events in the committed chain record.
        (r"(\d+) forecasts? graded", {"1": "graded"}),
        (r"(\d+) graded forecasts?", {"1": "graded"}),
        (r"graded (\d+) forecasts", {"1": "graded"}),
        (r"(\d+) `?ForecastGraded`? events", {"1": "graded"}),
        (r"(\d+) (?:forecasts )?re-graded", {"1": "regraded"}),
        (r"re-grades? (?:the )?(\d+)", {"1": "regraded"}),
        (r"on (\d+) live forecasts", {"1": "regraded"}),
    ]
    # Latencies are registry rows written "**48 s**".
    for key, label in (("lat_proposal_median", "Open → proposal, median"), ("lat_enforced_median", "Open → enforced, median"),
                       ("lat_proposal_worst", "Open → proposal, worst"), ("lat_enforced_worst", "Open → enforced, worst")):
        match = re.search(r"^\| " + re.escape(label) + r" \| \*\*(\d+) s\*\*", registry, re.MULTILINE)
        if match:
            canonical[key] = int(match.group(1))
    # The labelled 10 USD market-maker swaps, counted in the scenario record.
    scenario_record = json.loads((ROOT / "deployments" / "scenarios.json").read_text())
    scenario_record = scenario_record.get("scenarios", scenario_record) if isinstance(scenario_record, dict) else scenario_record
    canonical["swaps_10usd"] = sum(1 for x in scenario_record if x.get("kind") == "market_maker_swap" and x.get("amountUsd") == 10)
    # Phrasings found by the 5 December sweep, in the submission text, that no rule read: "567 cycles
    # opened on chain, 160 of them complete cycles", "of which 160 are complete cycles", "121 of 97
    # vetoes on a measured edge" (only the first number was checked), "the median open-to-proposal
    # latency is 51 s", "of which 2 opened a liquidity position", "22 labelled 10 USD swaps".
    patterns += [
        (r"(\d+) of them (?:complete|full) cycles", {"1": "full"}),
        (r"of which (\d+) (?:are|were) (?:complete|full) cycles", {"1": "full"}),
        (r"\d+ of (\d+) (?:economic )?vetoes? (?:were )?(?:made )?on a measured edge", {"1": "veto"}),
        (r"(\d+) opened a liquidity position", {"1": "moved_lp"}),
        (r"(\d+) labelled 10 USD", {"1": "swaps_10usd"}),
        (r"(\d+) scripted scenarios", {"1": "scenarios"}),
    ]
    for phrase, key in ((r"median open-to-proposal latency (?:is|was) (\d+) s", "lat_proposal_median"),
                        (r"median open-to-enforced latency (?:is|was) (\d+) s", "lat_enforced_median"),
                        (r"worst observed (?:enforcement|open-to-enforced latency) took (\d+) s", "lat_enforced_worst"),
                        (r"worst observed (?:proposal|open-to-proposal latency) took (\d+) s", "lat_proposal_worst")):
        if key in canonical:
            patterns.append((phrase, {"1": key}))
    canonical["answered_open"] = canonical["cycles"] - canonical["unanswered"]
    canonical["tests_total"] = canonical["foundry"] + canonical["python"] + canonical["dashboard"]
    # The measured/unmeasured split of the vetoes is generated from the chain by
    # scripts/measured-vetoes.py into docs/VETOES.md; prose must agree with it.
    vetoes = (ROOT / "docs" / "VETOES.md").read_text()
    canonical["veto_measured"] = int(re.search(r"On an edge the contract had measured:\*\* (\d+)", vetoes).group(1))
    canonical["veto_unmeasured"] = int(re.search(r"Before it had measured one\*\*[^:]*: (\d+)", vetoes).group(1))
    patterns += [
        (r"(\d+) (?:of (?:the )?\d+ )?(?:economic )?vetoes? (?:were )?(?:made |decided )?on a measured edge", {"1": "veto_measured"}),
        (r"measured (?:path|veto) (?:then )?fired \*{0,2}(\d+)\*{0,2} times", {"1": "veto_measured"}),
        (r"(\d+) (?:vetoes? )?(?:came )?before (?:the contract|it) had measured", {"1": "veto_unmeasured"}),
    ]

    failures: list[str] = []
    checked = 0

    # A table row that uses a registry label must carry the registry's value. This is the form
    # that drifted past the phrase patterns on 5 December ("| Cycles opened on chain | **536** |"
    # while the registry said 550).
    registry_rows = {
        m.group(1).strip(): int(m.group(2))
        for m in re.finditer(r"^\| ([^|\n]+?) \| \*\*(\d+)[^*\n]*\*\*", registry, re.MULTILINE)
        if not m.group(1).strip().startswith("`")
    }
    for path in DOCS:
        try:
            lines = path.read_text().splitlines()
        except FileNotFoundError:
            continue
        for number, line in enumerate(lines, 1):
            if HISTORICAL_MARKER in line:
                continue
            match = re.match(r"^\| ([^|]+?) \| \*\*(\d+)", line)
            if match and match.group(1).strip() in registry_rows:
                label, found = match.group(1).strip(), int(match.group(2))
                checked += 1
                if found != registry_rows[label]:
                    failures.append(
                        f"{relname(path)}:{number}: '{match.group(0)}' says {found}, registry {label!r} is {registry_rows[label]}"
                    )
    words = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
    for tens, value in (("twenty", 20), ("thirty", 30), ("forty", 40), ("fifty", 50)):
        words[tens] = value
        for unit, n in list(words.items())[1:10]:
            words[f"{tens}-{unit}"] = value + n
    outages = json.loads((ROOT / "deployments" / "outages.json").read_text())
    evidence = (ROOT / "docs" / "EVIDENCE.md").read_text()
    undiagnosed = int(re.search(r"(\d+) window\(s\) have no recorded cause", evidence).group(1))
    canonical["windows"] = len(outages.get("windows", outages)) + undiagnosed
    canonical["windows_diagnosed"] = canonical["windows"] - undiagnosed
    word_patterns = [
        (r"\bin (\w+) windows", "windows"),
        (r"of the (\w+) outage windows", "windows"),
        (r"all (\w+) are rendered", "windows"),
        (r"measured (?:economic )?veto fired (?:on chain )?(\w+) times", "veto_measured"),
        (r"\b([\w-]+) moves were made by the operator", "scenarios"),
        (r"\b([\w-]+) scripted moves", "scenarios"),
    ]
    for path in DOCS:
        try:
            lines = path.read_text().splitlines()
        except FileNotFoundError:
            continue
        for number, line in enumerate(lines, 1):
            if HISTORICAL_MARKER in line:
                continue  # checked against the frozen v1 values below
            for pattern, key in word_patterns:
                for match in re.finditer(pattern, line, re.IGNORECASE):
                    token = match.group(1).lower()
                    found = int(token) if token.isdigit() else words.get(token)
                    if found is None:
                        continue
                    checked += 1
                    if found != canonical[key]:
                        failures.append(
                            f"{relname(path)}:{number}: {match.group(0)!r} says "
                            f"{found}, record {key} is {canonical[key]}"
                        )
    for path in DOCS:
        try:
            lines = path.read_text().splitlines()
        except FileNotFoundError:
            continue
        for number, line in enumerate(lines, 1):
            if HISTORICAL_MARKER in line:
                continue  # checked against the frozen v1 values below
            for pattern, groups in patterns:
                for match in re.finditer(pattern, line):
                    for group, key in groups.items():
                        found = int(match.group(int(group)))
                        checked += 1
                        if found != canonical[key]:
                            failures.append(
                                f"{relname(path)}:{number}: {match.group(0)!r} says "
                                f"{found}, registry {key} is {canonical[key]}"
                            )

    # Lines marked as v1 history: every number on them must be a frozen v1 value.
    v1_numbers = frozen_v1_numbers()
    for path in DOCS:
        try:
            lines = path.read_text().splitlines()
        except FileNotFoundError:
            continue
        for number, line in enumerate(lines, 1):
            if HISTORICAL_MARKER not in line:
                continue
            for token in numbers_on(line):
                checked += 1
                if float(token.replace(",", "")) not in v1_numbers:
                    failures.append(
                        f"{relname(path)}:{number}: {token!r} on a {HISTORICAL_MARKER} line "
                        f"is not a value in deployments/v1-frozen.json"
                    )

    # Forecast skill is the off-chain re-grade on the forecast's own scale
    # (scripts/grade-forecasts.py), never the on-chain running error, whose scales differ.
    grading = json.loads((ROOT / "docs" / "FORECAST-GRADING.json").read_text())
    # The grading file must describe the registry's chain record, not an older one.
    for field, key in (("gradedOnChain", "graded"), ("gradedHere", "regraded")):
        checked += 1
        if grading.get(field) != canonical[key]:
            failures.append(f"docs/FORECAST-GRADING.json: {field} is {grading.get(field)}, registry {key} is {canonical[key]}")
    grading_counts: list = []
    grading_rows = [
        (r"[Vv]olatility, annualised \| \*{0,2}([\d,.]+)\*{0,2} \| ([\d,.]+) \| ([\d,.]+)", grading["volMaeBps"]),
        (r"[Ff]ee yield, annualised \| \*{0,2}([\d,.]+)\*{0,2} \| ([\d,.]+) \| ([\d,.]+)", grading["yieldMaeBps"]),
        # The prose form in "What's real vs simplified".
        (r"volatility (\d+(?:,\d{3})*(?:\.\d+)?) bps against last value (\d+(?:,\d{3})*(?:\.\d+)?) and EWMA (\d+(?:,\d{3})*(?:\.\d+)?)", grading["volMaeBps"]),
        (r"fee yield (\d+(?:,\d{3})*(?:\.\d+)?) bps against last value (\d+(?:,\d{3})*(?:\.\d+)?) and EWMA (\d+(?:,\d{3})*(?:\.\d+)?)", grading["yieldMaeBps"]),
    ]
    for path in DOCS:
        try:
            lines = path.read_text().splitlines()
        except FileNotFoundError:
            continue
        for number, line in enumerate(lines, 1):
            for pattern, expected in grading_counts:
                for match in re.finditer(pattern, line):
                    checked += 1
                    if int(match.group(1)) != expected:
                        failures.append(
                            f"{relname(path)}:{number}: {match.group(0)!r} says {match.group(1)}, "
                            f"docs/FORECAST-GRADING.json says {expected}"
                        )
            for pattern, expected in grading_rows:
                for match in re.finditer(pattern, line):
                    for group, name in zip((1, 2, 3), ("model", "last", "ewma")):
                        checked += 1
                        if abs(float(match.group(group).replace(",", "")) - expected[name]) > 0.05:
                            failures.append(
                                f"{relname(path)}:{number}: {name} error {match.group(group)} "
                                f"is not {expected[name]} in docs/FORECAST-GRADING.json"
                            )

    # Forecast skill may be stated only as the significance test decides
    # (scripts/forecast-significance.py), in one sentence shared with the dashboard.
    significance = json.loads((ROOT / "docs" / "FORECAST-SIGNIFICANCE.json").read_text())
    comparisons = list(significance["results"].values())
    n_forecasts = comparisons[0]["n"]
    checked += 1
    if any(c["n"] != canonical["regraded"] for c in comparisons):
        failures.append(f"docs/FORECAST-SIGNIFICANCE.json: n is {n_forecasts}, registry regraded is {canonical['regraded']}")
    if any(c["verdict"] == "higher" for c in comparisons):
        skill = f"higher error than a simple baseline on {n_forecasts} live forecasts"
    elif significance["allLower"]:
        worst = max(comparisons, key=lambda c: c["ci95Bps"][1])
        skill = (f"lower error than both baselines (mean difference {worst['meanDiffBps']} bps, "
                 f"95% CI [{worst['ci95Bps'][0]}, {worst['ci95Bps'][1]}], n={n_forecasts})")
    else:
        skill = f"comparable to simple baselines on {n_forecasts} live forecasts; the difference is not statistically significant"
    p_values = [c["dmP"] for c in comparisons]
    for path in DOCS:
        try:
            text = path.read_text()
        except FileNotFoundError:
            continue
        rel = relname(path)
        if path.name in HEADLINE_DOCS:
            checked += 1
            if skill not in text:
                failures.append(f"{rel}: does not state forecast skill as the test decides: {skill!r}")
        for number, line in enumerate(text.splitlines(), 1):
            for match in re.finditer(r"\bbeats? (?:both baselines|the (?:last-value|EWMA) baseline)", line, re.IGNORECASE):
                checked += 1
                failures.append(f"{rel}:{number}: {match.group(0)!r}: forecast skill is stated only as {skill!r}")
            for match in re.finditer(r"Diebold-Mariano p (?:runs )?(?:from )?([\d.]+) ?(?:to|–) ?([\d.]+)", line):
                checked += 1
                if (round(float(match.group(1)), 2), round(float(match.group(2)), 2)) != (round(min(p_values), 2), round(max(p_values), 2)):
                    failures.append(f"{rel}:{number}: {match.group(0)!r} is not the tested range {min(p_values):.2f}–{max(p_values):.2f}")

    # The committed ledger snapshot is what the docs and the dashboard read, so it must be the
    # file its metadata describes (rows, cycle range, digest) and it must agree with the chain
    # record cycle for cycle: every cycle with a ProposalPosted on chain up to the snapshot's
    # last cycle is in the snapshot, and nothing else is.
    snap_dir = ROOT / "agent" / "ledger" / "snapshots"
    snap_meta_path = snap_dir / "snapshot.json"
    if snap_meta_path.exists():
        import hashlib

        meta = json.loads(snap_meta_path.read_text())
        for name, digest in meta.get("files", {}).items():
            checked += 1
            target = snap_dir / name
            actual = hashlib.sha256(target.read_bytes()).hexdigest() if target.exists() else "missing"
            if actual != digest:
                failures.append(f"agent/ledger/snapshots/{name}: digest {actual[:12]} is not snapshot.json's {digest[:12]}")
        rows = [json.loads(line) for line in (snap_dir / "cycles-v2.snapshot.jsonl").read_text().splitlines() if line.strip()]
        ids = {row["cycleId"] for row in rows}
        checked += 1
        if len(rows) != meta["rows"] or min(ids) != meta["cycles"]["from"] or max(ids) != meta["cycles"]["to"]:
            failures.append(
                f"agent/ledger/snapshots/snapshot.json says {meta['rows']} rows, cycles {meta['cycles']['from']}–{meta['cycles']['to']}; "
                f"the file has {len(rows)} rows, cycles {min(ids)}–{max(ids)}"
            )
        # The documents name the snapshot they were written from; that label is the metadata's.
        import time as _time

        taken = _time.strptime(meta["takenAt"], "%Y-%m-%dT%H:%M:%SZ")
        label = (
            f"cycles {meta['cycles']['from']}–{meta['cycles']['to']}, taken {_time.strftime('%H:%M', taken)} UTC "
            f"on {taken.tm_mday} {_time.strftime('%B %Y', taken)}"
        )
        label_rx = re.compile(r"cycles \d+–\d+, taken \d\d:\d\d UTC on \d{1,2} [A-Z][a-z]+ \d{4}")
        for path in DOCS:
            try:
                text = path.read_text()
            except FileNotFoundError:
                continue
            rel = relname(path)
            for number, line in enumerate(text.splitlines(), 1):
                for match in label_rx.finditer(line):
                    checked += 1
                    if match.group(0) != label:
                        failures.append(f"{rel}:{number}: {match.group(0)!r} is not the committed snapshot's {label!r}")
            if path.name in HEADLINE_DOCS:
                checked += 1
                if label not in text:
                    failures.append(f"{rel}: does not name the ledger snapshot it was written from: {label!r}")
        # The forecast figures come from the same refresh: both files carry the snapshot's label.
        for name in ("FORECAST-GRADING.json", "FORECAST-SIGNIFICANCE.json"):
            checked += 1
            found = json.loads((ROOT / "docs" / name).read_text()).get("snapshot")
            if found != label:
                failures.append(f"docs/{name}: snapshot {found!r} is not the committed snapshot's {label!r}")
        # The README and VERIFY state the graded count, on a line that names the snapshot.
        graded_rx = re.compile(r"(\d+) forecasts graded on chain")
        for path in DOCS:
            if path.name not in ("README.md", "VERIFY.md"):
                continue
            checked += 1
            lines = [l for l in path.read_text().splitlines() if graded_rx.search(l)]
            if not any(label in l for l in lines):
                failures.append(f"{relname(path)}: does not state the graded-forecast count with the snapshot label {label!r}")
        chain_posted = {
            row["cycleId"]
            for row in (json.loads(line) for line in (ROOT / "agent" / "ledger" / "chain-events.jsonl").read_text().splitlines() if line.strip())
            if isinstance(row.get("cycleId"), int) and row.get("posted") and row["cycleId"] <= meta["cycles"]["to"]
        }
        checked += 1
        if chain_posted != ids:
            failures.append(
                f"ledger snapshot and chain record disagree: on chain only {sorted(chain_posted - ids)[:10]}, in snapshot only {sorted(ids - chain_posted)[:10]}"
            )

    # The backtest report's provenance labels: each full-range LP figure and the history size it
    # names must be the backtest's own (agent/models/metrics.json), so a label cannot drift from
    # the run it describes.
    bench = ROOT / "docs" / "BENCHMARK.md"
    metrics_path = ROOT / "agent" / "models" / "metrics.json"
    if bench.exists() and metrics_path.exists():
        metrics = json.loads(metrics_path.read_text())
        window = metrics["evaluationWindow"]
        endpoints = (window["priceEnd"] / window["priceStart"]) ** 0.5 * 100 - 100
        strategies = metrics["strategies"]["model_contract"]["lp_price_factor"] * 100 - 100
        tail_fall = (1 - metrics["strategies"]["model_contract"]["lp_price_factor"] ** 2) * 100
        text = bench.read_text()
        for number, line in enumerate(text.splitlines(), 1):
            if not line.startswith("**Provenance.**"):
                continue
            for pattern, want, what in (
                (r"This (-\d+\.\d+)% is measured between the evaluation window's two endpoint bars", f"{endpoints:.2f}", "the endpoint-bar LP move"),
                (r"The (-\d+\.\d+)% in the strategy tables", f"{strategies:.2f}", "the strategies' LP price factor"),
                (r"the price fell (\d+\.\d+)%\.", f"{tail_fall:.2f}", "the price fall over the strategies' bars"),
                (r"the (\d+) bars it used", str(metrics["historyBars"]), "historyBars"),
                (r"\((\d+) bars, 19:45 UTC", str(metrics["historyBars"]), "historyBars"),
            ):
                for match in re.finditer(pattern, line):
                    checked += 1
                    if match.group(1) != want:
                        failures.append(f"{relname(bench)}:{number}: {what} says {match.group(1)}, agent/models/metrics.json gives {want}")

    # Uptime is stated from the chain or not at all. The agent runs on a laptop with documented
    # host gaps, so no document may call the run continuous or claim a 24-hour run; "the last 24
    # hours" names a window and is allowed. Once the host fix is recorded, the post-fix answered
    # share is the headline: README and VERIFY must state it as docs/UPTIME.json has it.
    uptime_path = ROOT / "docs" / "UPTIME.json"
    uptime = json.loads(uptime_path.read_text()) if uptime_path.exists() else None
    banned = re.compile(
        r"\bcontinuous(?:ly)?\b|\b24/7\b|\baround the clock\b|\bwithout (?:a )?(?:break|interruption)\b"
        r"|(?<!last )\b(?:24|twenty-four)[- ]hours?\b(?! answered)",
        re.IGNORECASE,
    )
    # The post-fix share is never quoted alone: the headline states the whole-run share and the
    # post-fix share, with the fix cycle, side by side, exactly as docs/UPTIME.json has them.
    headline = None
    if uptime and uptime.get("sinceFix") and uptime["sinceFix"]["cycles"]:
        whole, fix = uptime["wholeRun"], uptime["sinceFix"]
        headline = (
            f"answered {whole['answered']} of {whole['cycles']} cycles over the whole run ({whole['share']:.0%}); "
            f"{fix['answered']} of {fix['cycles']} since the host fix at cycle {uptime['fix']['fixCycle']} ({fix['share']:.0%})"
        )
    for path in DOCS:
        try:
            text = path.read_text()
        except FileNotFoundError:
            continue
        rel = relname(path)
        for number, line in enumerate(text.splitlines(), 1):
            for match in banned.finditer(line):
                checked += 1
                failures.append(f"{rel}:{number}: {match.group(0)!r}: uptime is stated from docs/UPTIME.json, never as continuous")
            if uptime and uptime.get("missedByKind"):
                for phrase, kind in (
                    (r"\b(\d+) host gaps?\b", "host"),
                    (r"\b(\d+) agent errors?\b", "error"),
                    (r"\b(\d+) agent chose not to act\b", "declined"),
                    (r"\b(\d+) (?:cycles? )?undiagnosed\b", "undiagnosed"),
                ):
                    for match in re.finditer(phrase, line):
                        checked += 1
                        if int(match.group(1)) != uptime["missedByKind"][kind]:
                            failures.append(
                                f"{rel}:{number}: {match.group(0)!r} says {match.group(1)}, docs/UPTIME.json missedByKind.{kind} is {uptime['missedByKind'][kind]}"
                            )
            if re.search(r"since the host fix", line):
                checked += 1
                if headline is None or headline not in line:
                    failures.append(
                        f"{rel}:{number}: a post-fix figure must be stated as docs/UPTIME.json's whole-run and post-fix pair: {headline!r}"
                    )
        # The answered count includes proposals that reached the contract after their cycle had
        # expired; the documents say how many, exactly as docs/UPTIME.md generates the sentence.
        if uptime and "lateAnswers" in uptime:
            uptime_md = ROOT / "docs" / "UPTIME.md"
            late_sentence = next((l for l in (uptime_md.read_text() if uptime_md.exists() else "").splitlines() if "reached the contract" in l), None)
            if path.name in HEADLINE_DOCS or "reached the contract after" in text:
                checked += 1
                if not late_sentence or late_sentence not in text:
                    failures.append(f"{rel}: must state the late answers as docs/UPTIME.md does: {late_sentence!r}")
        if headline and path.name in HEADLINE_DOCS:
            checked += 1
            if headline not in text:
                failures.append(f"{rel}: does not state the uptime headline {headline!r}")

    # The live dashboard has one address, written once in the deployment record. A link to
    # any other *.vercel.app host is a link to a deployment that is no longer the entry.
    deployment = json.loads((ROOT / "deployments" / "base-sepolia.json").read_text())
    live_url = deployment.get("dashboardUrl")
    if not live_url:
        failures.append("deployments/base-sepolia.json has no dashboardUrl")
    else:
        live_host = urlparse(live_url).netloc
        for path in DOCS:
            try:
                lines = path.read_text().splitlines()
            except FileNotFoundError:
                continue
            for number, line in enumerate(lines, 1):
                for host in re.findall(r"\b([a-z0-9-]+\.vercel\.app)\b", line):
                    checked += 1
                    if host != live_host:
                        failures.append(
                            f"{relname(path)}:{number}: links {host}, but the live dashboard is {live_host}"
                        )

    if failures:
        for failure in failures:
            print(failure, file=sys.stderr)
        print(f"{len(failures)} drifted count(s) across {checked} checked phrases", file=sys.stderr)
        return 1
    print(f"{checked} count phrases agree with docs/CLAIMS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
