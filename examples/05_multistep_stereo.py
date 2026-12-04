"""Run a multistep stereochemistry and substituent edit through candidate IDs."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from molhands import MolHands


def run() -> dict:
    with tempfile.TemporaryDirectory(prefix="molhands-example-multistep-") as workdir:
        editor = MolHands(state_dir=Path(workdir))
        parent = editor.register_reference("C[C@H](O)F", label="example:chiral-parent")

        parent_atoms = editor.inspect_candidate(parent.candidate_id)["structure"]["atoms"]
        stereocenter = next(
            atom
            for atom in parent_atoms
            if atom["element"] == "C" and atom["cip_code"] == "R"
        )
        inverted = editor.invert_atom_stereocenter(
            parent.candidate_id,
            atom_index=int(stereocenter["atom_index"]),
        )

        inverted_atoms = editor.inspect_candidate(inverted.candidate_id)["structure"]["atoms"]
        fluorine = next(atom for atom in inverted_atoms if atom["element"] == "F")
        final = editor.mutate_atom(
            inverted.candidate_id,
            atom_index=int(fluorine["atom_index"]),
            new_element="Cl",
        )
        editor.commit_batch([final.candidate_id])

        return {
            "parent": {
                "candidate_id": parent.candidate_id,
                "smiles": parent.canonical_smiles,
            },
            "step_1": {
                "operation": inverted.operation,
                "candidate_id": inverted.candidate_id,
                "smiles": inverted.canonical_smiles,
                "before_cip": inverted.provenance["before_cip"],
                "after_cip": inverted.provenance["after_cip"],
            },
            "step_2": {
                "operation": final.operation,
                "candidate_id": final.candidate_id,
                "smiles": final.canonical_smiles,
            },
            "final_diff": editor.compare_candidates(
                parent.candidate_id,
                final.candidate_id,
            ),
        }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
