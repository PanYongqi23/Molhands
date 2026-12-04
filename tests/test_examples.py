from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def _run_example(name: str) -> dict:
    result = subprocess.run(
        [sys.executable, str(EXAMPLES / name)],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_atom_edit_example_creates_a_non_reference_candidate() -> None:
    payload = _run_example("01_atom_edit.py")
    assert payload["parent_smiles"] == "c1ccccc1"
    assert payload["child_smiles"] == "c1ccncc1"
    assert payload["child_candidate_id"] != payload["parent_candidate_id"]
    assert payload["actual_diff"]["changed"] is True


@pytest.mark.skipif(
    importlib.util.find_spec("crem") is None,
    reason="CReM is an optional dependency",
)
def test_fragment_example_returns_multiple_verified_candidates() -> None:
    payload = _run_example("02_fragment_candidates.py")
    assert 1 <= len(payload["candidates"]) <= 3
    assert all(row["candidate_id"] for row in payload["candidates"])
    assert all(row["smiles"] for row in payload["candidates"])


@pytest.mark.skipif(
    importlib.util.find_spec("molcano") is None,
    reason="MOLCANO is an optional dependency",
)
def test_fused_ring_example_preserves_edge_provenance() -> None:
    payload = _run_example("03_fused_ring.py")
    assert payload["ring_count"] == 2
    assert payload["aromatic_ring_count"] == 2
    assert payload["provenance"]["candidate_edge_id"]
    assert payload["provenance"]["extension_edge_id"]


def test_rejected_example_fails_closed_with_a_chemically_specific_error() -> None:
    payload = _run_example("04_rejected_edit.py")
    assert payload["rejected"] is True
    assert payload["error_type"] == "InvalidStructureError"
    assert "not bonded" in payload["message"]


def test_multistep_stereo_example_preserves_lineage_and_stereo_diff() -> None:
    payload = _run_example("05_multistep_stereo.py")
    assert payload["step_1"]["before_cip"] == "R"
    assert payload["step_1"]["after_cip"] == "S"
    assert payload["step_1"]["candidate_id"] != payload["parent"]["candidate_id"]
    assert payload["step_2"]["candidate_id"] != payload["step_1"]["candidate_id"]
    assert payload["final_diff"]["stereo_changed"] is True
    assert "R" in payload["final_diff"]["stereo_changes"]["parent_atom_centers"].values()
    assert "S" in payload["final_diff"]["stereo_changes"]["child_atom_centers"].values()
    assert payload["final_diff"]["added_atoms"] == {"Cl": 1}
    assert payload["final_diff"]["removed_atoms"] == {"F": 1}
