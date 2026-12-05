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
DOCS = ["README.md", "VERIFY.md"]


def mp4_duration_seconds(data: bytes) -> float:
    at = data.index(b"mvhd") - 4
    version = data[at + 8]
    if version == 1:
        timescale, duration = struct.unpack(">IQ", data[at + 28 : at + 40])
    else:
        timescale, duration = struct.unpack(">II", data[at + 20 : at + 28])
    return duration / timescale


def test_every_cited_hash_is_the_committed_video():
    digest = hashlib.sha256(VIDEO.read_bytes()).hexdigest()
    cited = 0
    for path in DOCS:
        text = (REPO_ROOT / path).read_text()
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
    assert cited >= 1, cited


def test_the_video_is_under_three_minutes():
    seconds = mp4_duration_seconds(VIDEO.read_bytes())
    assert 60 < seconds < 180, seconds


def test_the_v1_outage_the_film_narrates_is_in_the_readme():
    """The film says the first run wrote off 586 cycles while its agent was down for a week.

    That record lived in the README's run section; a rewrite once dropped it, which left the
    film's claim with no source in the repository. The row, its range and the sentence that
    explains it must stay, next to the v1 deployment record they come from.
    """
    readme = (REPO_ROOT / "README.md").read_text()
    assert "| Longest unanswered run | 586 cycles (182–767, 17–24 Nov) (v1) |" in readme
    assert "The 586-cycle run (v1) is the week the v1 agent process was down." in readme
    assert (REPO_ROOT / "deployments" / "base-sepolia-v1.json").exists()
