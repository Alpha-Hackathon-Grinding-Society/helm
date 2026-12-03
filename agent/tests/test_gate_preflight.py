"""The live gate must refuse to run, and say why, when a fresh clone is not set up.

Before the preflight, a clone without `agent/.venv` printed nine FAIL lines that looked like
deployment defects. These tests need no network: the preflight exits before any RPC call.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / "scripts" / "verify-deployment.sh"

pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")


def run_gate(python: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHON=python, BASE_RPC="http://127.0.0.1:9", LASNA_RPC="http://127.0.0.1:9")
    return subprocess.run(
        ["bash", str(GATE)], env=env, capture_output=True, text=True, timeout=30
    )


def test_missing_python_stops_before_any_check(tmp_path):
    result = run_gate(str(tmp_path / "no-venv" / "bin" / "python"))
    assert result.returncode == 2
    assert "setup is incomplete, nothing was checked" in result.stderr
    assert "uv sync --extra dev" in result.stderr
    assert "FAIL" not in result.stdout


def test_message_points_at_the_readme(tmp_path):
    result = run_gate(str(tmp_path / "missing"))
    assert 'Run it from a fresh clone" in README.md' in result.stderr
