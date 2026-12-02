"""Generate several verified fragment replacements from one parent."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from molhands import MolHands


def run() -> dict:
    with tempfile.TemporaryDirectory(prefix="molhands-example-fragment-") as workdir:
        editor = MolHands(state_dir=Path(workdir))
        parent = editor.register_reference("Cc1ccccc1", label="example:toluene")
        candidates = editor.mutate_fragment(
            parent.candidate_id,
            limit=3,
            seed=17,
            max_size=6,
        )
        return {
            "parent_candidate_id": parent.candidate_id,
            "parent_smiles": parent.canonical_smiles,
            "candidates": [
                {
                    "candidate_id": candidate.candidate_id,
                    "smiles": candidate.canonical_smiles,
                    "formula": candidate.molecular_formula,
                    "backend": candidate.backend,
                }
                for candidate in candidates
            ],
        }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
