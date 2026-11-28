"""The claims registry must report the compiler that built the artifact.

The audit found `scripts/claims.py` reading the *system* `solc` and printing it as the
compiler of the deployed contracts. The system binary was `0.8.27`; the Foundry artifact
was built with `0.8.29`. A judge who rebuilds and compares finds the mismatch, and every
other number in the registry becomes suspect with it.

These tests pin the behaviour: the version comes from the artifact's own metadata, a
missing artifact is a loud failure rather than a fallback, and the artifact has to agree
with the version `contracts/foundry.toml` pins.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CLAIMS_PATH = REPO_ROOT / "scripts" / "claims.py"


def load_claims_module():
    """Import `scripts/claims.py` as a module, the way the registry is run."""
    spec = importlib.util.spec_from_file_location("helm_claims", CLAIMS_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["helm_claims"] = module
    spec.loader.exec_module(module)
    return module


claims = load_claims_module()


def write_artifact(path: Path, version: str) -> None:
    path.write_text(
        json.dumps(
            {
                "metadata": {"compiler": {"version": version}},
                "deployedBytecode": {"object": "0x00"},
            }
        )
    )


def test_the_artifact_version_is_read_from_the_artifact(tmp_path: Path) -> None:
    artifact = tmp_path / "HelmVault.json"
    write_artifact(artifact, "0.8.29+commit.ab55807c")

    assert claims.compiler_version_from_artifact(artifact) == "0.8.29+commit.ab55807c"


def test_a_missing_artifact_is_a_loud_failure(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as excinfo:
        claims.compiler_version_from_artifact(tmp_path / "not-there.json")

    assert "artifact" in str(excinfo.value).lower()


def test_an_artifact_without_a_compiler_version_is_a_loud_failure(tmp_path: Path) -> None:
    artifact = tmp_path / "HelmVault.json"
    artifact.write_text(json.dumps({"deployedBytecode": {"object": "0x00"}}))

    with pytest.raises(SystemExit):
        claims.compiler_version_from_artifact(artifact)


def test_the_artifact_has_to_agree_with_foundry_toml() -> None:
    with pytest.raises(SystemExit) as excinfo:
        claims.check_compiler_matches("0.8.27+commit.40a35a09", 'solc = "0.8.29"')

    assert "foundry.toml" in str(excinfo.value)


def test_matching_versions_pass() -> None:
    claims.check_compiler_matches("0.8.29+commit.ab55807c", 'solc = "0.8.29"')


def test_the_pinned_version_is_parsed_out_of_foundry_toml() -> None:
    assert claims.expected_solc_version('solc = "0.8.29"') == "0.8.29"
    assert claims.expected_solc_version('solc_version = "0.8.29"') == "0.8.29"
    assert claims.expected_solc_version("optimizer = true") is None


def test_the_committed_artifact_matches_the_committed_build_settings() -> None:
    """The real pair, in the real repository: this is the check that failed at audit time."""
    artifact = REPO_ROOT / "contracts" / "out" / "HelmVault.sol" / "HelmVault.json"
    if not artifact.exists():
        pytest.skip("no Foundry artifact built; run 'cd contracts && forge build'")

    foundry_toml = (REPO_ROOT / "contracts" / "foundry.toml").read_text()
    claims.check_compiler_matches(claims.compiler_version_from_artifact(artifact), foundry_toml)
