#!/usr/bin/env python3
"""Write the uptime pair and the ledger-snapshot label into the documents, from the files.

The pair is docs/UPTIME.json's whole-run and post-fix answered shares, side by side; the label
is agent/ledger/snapshots/snapshot.json's cycle range and UTC time. Both are replaced wherever
they already appear (or where a {{UPTIME_HEADLINE}} / {{LEDGER_SNAPSHOT}} placeholder stands),
so a refresh never leaves an old figure behind. The claims guard checks the result.

    python3 scripts/fill-uptime.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ["README.md", "VERIFY.md"]
# The operator's private notes (outside the repository), if listed, get the same figures.
EXTRA = [extra for extra in os.environ.get("HELM_CLAIMS_EXTRA", "").split(":") if extra]
PAIR = re.compile(r"answered \d+ of \d+ cycles over the whole run \(\d+%\); \d+ of \d+ since the host fix at cycle \d+ \(\d+%\)")
LABEL = re.compile(r"cycles \d+–\d+, taken \d\d:\d\d UTC on \d{1,2} [A-Z][a-z]+ \d{4}")


def headline(uptime: dict) -> str:
    whole, fix = uptime["wholeRun"], uptime["sinceFix"]
    return (
        f"answered {whole['answered']} of {whole['cycles']} cycles over the whole run ({whole['share']:.0%}); "
        f"{fix['answered']} of {fix['cycles']} since the host fix at cycle {uptime['fix']['fixCycle']} ({fix['share']:.0%})"
    )


def snapshot_label(meta: dict) -> str:
    at = time.strptime(meta["takenAt"], "%Y-%m-%dT%H:%M:%SZ")
    return f"cycles {meta['cycles']['from']}–{meta['cycles']['to']}, taken {time.strftime('%H:%M', at)} UTC on {at.tm_mday} {time.strftime('%B %Y', at)}"


def main() -> int:
    uptime = json.loads((ROOT / "docs" / "UPTIME.json").read_text())
    if not uptime.get("sinceFix") or not uptime["sinceFix"]["cycles"]:
        print("fill-uptime: docs/UPTIME.json has no post-fix cycles yet; refusing to write a pair", file=sys.stderr)
        return 1
    meta = json.loads((ROOT / "agent" / "ledger" / "snapshots" / "snapshot.json").read_text())
    pair, label = headline(uptime), snapshot_label(meta)
    for rel in DOCS + EXTRA:
        path = ROOT / rel  # an absolute EXTRA path stays absolute
        if not path.exists():
            continue
        text = path.read_text()
        text = PAIR.sub(pair, text.replace("{{UPTIME_HEADLINE}}", pair))
        text = LABEL.sub(label, text.replace("{{LEDGER_SNAPSHOT}}", label))
        path.write_text(text)
    print(f"pair:     {pair}")
    print(f"snapshot: {label}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
