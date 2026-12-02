"""Fuse two ring systems through explicit graph-derived edges."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from molhands import MolHands


def run() -> dict:
    with tempfile.TemporaryDirectory(prefix="molhands-example-fused-") as workdir:
        editor = MolHands(state_dir=Path(workdir))
        parent = editor.register_template("benzene")
        inspected = editor.inspect_candidate(parent.candidate_id)
        candidate_edge_id = inspected["fusion_edges"][0]["edge_id"]
        template = editor.templates.get("pyridine")
        template_edge_id = template.fusion_edges[0].edge_id
        child = editor.fuse_candidate_with_template(
            parent.candidate_id,
            candidate_edge_id=candidate_edge_id,
            template_id="pyridine",
            template_edge_id=template_edge_id,
        )
        return {
            "parent_candidate_id": parent.candidate_id,
            "child_candidate_id": child.candidate_id,
            "parent_smiles": parent.canonical_smiles,
            "child_smiles": child.canonical_smiles,
            "formula": child.molecular_formula,
            "ring_count": child.validation.ring_count,
            "aromatic_ring_count": child.validation.aromatic_ring_count,
            "candidate_edge_id": candidate_edge_id,
            "template_id": "pyridine",
            "template_edge_id": template_edge_id,
            "provenance": child.provenance,
        }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
