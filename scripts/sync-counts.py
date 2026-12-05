#!/usr/bin/env python3
"""Bring every count phrase the claims guard checks up to docs/CLAIMS.md, and nothing else.

Runs the guard, reads each "FILE:LINE: 'PHRASE' says X, registry NAME is Y" it reports, and
replaces X with Y inside that phrase on that line, until the guard reports no count drift.
Only phrases the guard itself matched are touched, so prose, dated history written so the
guard does not read it as current, and anything the registry does not hold stay as they are.

    python3 scripts/sync-counts.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRIFT = re.compile(r"^(\S+?):(\d+): '(.+)' says (\d+), (?:registry|record) .+? is (\d+)$")


def main() -> int:
    for _ in range(10):
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "check-claims.py")], cwd=ROOT, capture_output=True, text=True)
        drifts = [m.groups() for line in (out.stdout + out.stderr).splitlines() if (m := DRIFT.match(line))]
        if not drifts:
            print("sync-counts: no count drift")
            return 0
        changed = 0
        for rel, number, phrase, old, new in drifts:
            path = ROOT / rel
            lines = path.read_text().split("\n")
            i = int(number) - 1
            updated = re.sub(rf"(?<!\d){old}(?!\d)", new, phrase, count=1)
            if phrase in lines[i] and updated != phrase:
                lines[i] = lines[i].replace(phrase, updated, 1)
                path.write_text("\n".join(lines))
                changed += 1
                print(f"{rel}:{number}: {phrase!r} -> {updated!r}")
        if not changed:
            print("sync-counts: drift the phrase rewrite cannot fix; see the guard", file=sys.stderr)
            return 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
