"""The docs must cite the video that is actually committed, and it must fit the limit.

The hash and duration of `docs/helm-demo.mp4` are typed into five documents. When the video
was re-recorded they drifted: the docs kept describing the previous take. This pins every
cited sha256 (full or abbreviated) to the committed file, and reads the duration from the
MP4 container itself (`mvhd`), so the three-minute limit is checked without ffprobe.
"""

from __future__ import annotations

import hashlib
import re
import struct
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
VIDEO = REPO_ROOT / "docs" / "helm-demo.mp4"
DOCS = ["README.md", "STATUS.md", "docs/SUBMISSION.md", "docs/DEMO-SCRIPT.md", "docs/EVENT-RULES.md"]


def mp4_duration_seconds(data: bytes) -> float:
    at = data.index(b"mvhd") - 4
    version = data[at + 8]
    if version == 1:
        timescale, duration = struct.unpack(">IQ", data[at + 28 : at + 40])
    else:
        timescale, duration = struct.unpack(">II", data[at + 20 : at + 28])
    return duration / timescale


def current_line(path: str, text: str) -> str:
    """STATUS keeps a dated history; only its current Video row is a claim about this file."""
    if path != "STATUS.md":
        return text
    return next(line for line in text.splitlines() if line.startswith("| Video |"))


def test_every_cited_hash_is_the_committed_video():
    digest = hashlib.sha256(VIDEO.read_bytes()).hexdigest()
    cited = 0
    for path in DOCS:
        text = current_line(path, (REPO_ROOT / path).read_text())
        for match in re.finditer(r"sha256[^`]*`([0-9a-f]{8,64})(?:…([0-9a-f]{4}))?`", text):
            # Only hashes cited for the video: other artifacts' hashes sit in the same docs.
            before = text[max(0, match.start() - 400) : match.start()].lower()
            if not any(word in before for word in ("helm-demo", "video", "recording")):
                continue
            head, tail = match.group(1), match.group(2)
            cited += 1
            assert digest.startswith(head), f"{path} cites {head}, the committed video is {digest}"
            if tail:
                assert digest.endswith(tail), f"{path} cites …{tail}, the committed video is {digest}"
    assert cited >= 4, cited


def test_the_video_is_under_three_minutes():
    seconds = mp4_duration_seconds(VIDEO.read_bytes())
    assert 60 < seconds < 180, seconds
