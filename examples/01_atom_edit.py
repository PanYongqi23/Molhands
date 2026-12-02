"""Edit one atom through a stable candidate interface."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from molhands import MolHands


def run() -> dict:
    with tempfile.TemporaryDirectory(prefix="molhands-example-atom-") as workdir:
        editor = MolHands(state_dir=Path(workdir))
        parent = editor.register_reference("c1ccccc1", label="example:benzene")
        child = editor.mutate_atom(
            parent.candidate_id,
            atom_index=0,
            new_element="N",
        )
        return {
            "parent_candidate_id": parent.candidate_id,
            "child_candidate_id": child.candidate_id,
            "parent_smiles": parent.canonical_smiles,
            "child_smiles": child.canonical_smiles,
            "operation": child.operation,
            "actual_diff": child.provenance["actual_diff"],
        }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
