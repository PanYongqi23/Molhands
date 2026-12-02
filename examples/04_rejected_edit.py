"""Show a failed operation with an actionable chemistry error."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from molhands import MolHands
from molhands.errors import InvalidStructureError


def run() -> dict:
    with tempfile.TemporaryDirectory(prefix="molhands-example-reject-") as workdir:
        editor = MolHands(state_dir=Path(workdir))
        parent = editor.register_reference("c1ccccc1", label="example:benzene")
        try:
            editor.change_bond(
                parent.candidate_id,
                begin_atom_index=0,
                end_atom_index=3,
                order="double",
            )
        except InvalidStructureError as exc:
            return {
                "parent_candidate_id": parent.candidate_id,
                "parent_smiles": parent.canonical_smiles,
                "rejected": True,
                "error_type": type(exc).__name__,
                "message": str(exc),
            }
        raise AssertionError("the invalid bond edit was unexpectedly accepted")


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
