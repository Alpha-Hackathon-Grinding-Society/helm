"""Host gaps: the agent was not running for a while, and the cycles that went with it.

The agent runs on a laptop. When the laptop sleeps, the WSL VM is frozen and its wall clock
jumps forward on resume; when the VM runs out of memory, everything stalls; when the VM is
shut down, the agent is simply gone. In every case the contract writes the open cycles off
safely, but the record used to show only "skipped, the freshness window closed", which reads
the same as the agent deciding not to act. This module labels the gap instead:

  * ``suspended``: wall-clock time advanced much more than monotonic time between two loop
    passes (the clock was corrected forward after a freeze);
  * ``stalled``: monotonic time itself advanced too far in one pass (the process or the host
    was starved, as under memory exhaustion);
  * ``down``: at startup, the last heartbeat written by a previous run is old (the process or
    the VM was not running at all).

Each gap is appended to ``agent/ledger/host-gaps.jsonl`` once the next answering pass has
run, together with the range of cycles that pass skipped because their windows had closed.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

GAP_THRESHOLD_SEC = 180.0
# One loop pass can legitimately take minutes (a proposal, an explanation, a 45 s reconcile), so a
# pass only counts as a stall when it outlasts a whole cycle's 600 s window.
STALL_THRESHOLD_SEC = 600.0


@dataclass
class Gap:
    kind: str
    start: float
    end: float
    skipped: list[int] = field(default_factory=list)

    @property
    def seconds(self) -> int:
        return int(self.end - self.start)

    def row(self) -> dict:
        return {
            "hostGap": {
                "kind": self.kind,
                "start": int(self.start),
                "end": int(self.end),
                "startUtc": _utc(self.start),
                "endUtc": _utc(self.end),
                "seconds": int(self.end - self.start),
            },
            "cyclesSkipped": [min(self.skipped), max(self.skipped)] if self.skipped else None,
            "cyclesSkippedCount": len(self.skipped),
        }

    def line(self) -> str:
        span = f"cycles {min(self.skipped)}–{max(self.skipped)} skipped" if self.skipped else "no cycle skipped"
        return f"host gap ({self.kind}): {_utc(self.start)} → {_utc(self.end)} ({int(self.end - self.start)} s); {span}"


def _utc(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))


class GapDetector:
    """Call ``tick()`` once per loop pass; it returns a Gap when the host was away."""

    def __init__(
        self,
        threshold_sec: float = GAP_THRESHOLD_SEC,
        stall_sec: float = STALL_THRESHOLD_SEC,
        wall: Callable[[], float] = time.time,
        mono: Callable[[], float] = time.monotonic,
    ) -> None:
        self.threshold = threshold_sec
        self.stall = stall_sec
        self.wall, self.mono = wall, mono
        self.last_wall, self.last_mono = wall(), mono()

    def tick(self) -> Gap | None:
        wall, mono = self.wall(), self.mono()
        d_wall, d_mono = wall - self.last_wall, mono - self.last_mono
        start = self.last_wall
        self.last_wall, self.last_mono = wall, mono
        if d_wall - d_mono > self.threshold:
            return Gap("suspended", start, wall)
        if d_mono > self.stall:
            return Gap("stalled", start, wall)
        return None


def startup_gap(heartbeat: Path, now: float, threshold_sec: float = GAP_THRESHOLD_SEC) -> Gap | None:
    """A gap between the previous run's last heartbeat and this start, if it is long enough."""
    try:
        last = float(heartbeat.read_text().strip())
    except (OSError, ValueError):
        return None
    return Gap("down", last, now) if now - last > threshold_sec else None


def beat(heartbeat: Path, now: float) -> None:
    try:
        heartbeat.write_text(f"{now:.0f}\n")
    except OSError:
        pass  # a heartbeat that cannot be written only costs the next startup its gap label


def record(gap: Gap, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        handle.write(json.dumps(gap.row(), sort_keys=True) + "\n")
