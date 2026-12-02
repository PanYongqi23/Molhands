from __future__ import annotations

from pathlib import Path

from molhands import MolHands
from molhands.backends.crem_backend import CremBackend
from molhands.errors import BackendUnavailableError


def test_general_core_remains_ready_without_crem(
    monkeypatch,
    tmp_path: Path,
) -> None:
    def unavailable():
        raise BackendUnavailableError("CReM is not installed")

    monkeypatch.setattr(CremBackend, "_load_modules", staticmethod(unavailable))
    editor = MolHands(profile="general", state_dir=tmp_path)
    health = editor.health()
    crem = next(backend for backend in health.backends if backend.name == "crem")

    assert health.ready is True
    assert crem.available is False

    parent = editor.register_reference("c1ccccc1")
    child = editor.mutate_atom(
        parent.candidate_id,
        atom_index=0,
        new_element="N",
    )
    assert child.canonical_smiles == "c1ccncc1"
