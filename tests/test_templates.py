from __future__ import annotations

import gzip
import hashlib
import importlib.util
from pathlib import Path

import pytest
from rdkit import Chem

from molhands import MolHands
from molhands.config import (
    configure_crem_database,
    load_state_config,
    resolve_crem_database,
)
from molhands.datasets import (
    STANDARD_CREM_DATABASE,
    CremDatabaseSpec,
    install_standard_crem_database,
)
from molhands.errors import BackendUnavailableError, InvalidStructureError
from molhands.templates import FragmentTemplateRegistry

requires_molcano = pytest.mark.skipif(
    importlib.util.find_spec("molcano") is None,
    reason="MOLCANO is an optional dependency",
)


def test_template_library_is_versioned_and_self_validating() -> None:
    registry = FragmentTemplateRegistry()
    assert registry.version == "1.0.0"
    assert len(registry) >= 30

    benzene = registry.get("benzene")
    assert benzene.ring_count == 1
    assert benzene.fusion_edges
    naphthalene = registry.get("naphthalene")
    assert any(edge.bond_ring_membership == 2 for edge in naphthalene.fusion_edges)

    triazine = registry.get("triazine-135")
    assert triazine.fusion_edges
    assert any("N" in edge.atoms for edge in triazine.fusion_edges)

    for template in registry.list(limit=len(registry)):
        if not template.fusion_edges:
            continue
        edges = registry.unique_fusion_edges(template.smiles)
        assert edges
        for _, tagged in edges:
            assert Chem.MolFromSmarts(tagged) is not None


@requires_molcano
def test_candidate_can_be_fused_to_a_selected_template_edge(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    base = editor.register_template("benzene")
    base_edge = editor.templates.get("benzene").fusion_edges[0]
    pyridine_edge = editor.templates.get("pyridine").fusion_edges[0]
    inspected = editor.inspect_candidate(base.candidate_id)
    assert inspected["fusion_edges"]
    assert inspected["fusion_edges"][0]["edge_id"] == base_edge.edge_id

    candidate = editor.fuse_candidate_with_template(
        base.candidate_id,
        candidate_edge_id=base_edge.edge_id,
        template_id="pyridine",
        template_edge_id=pyridine_edge.edge_id,
    )
    assert candidate.validation.ring_count == 2
    assert candidate.validation.aromatic_ring_count == 2
    assert candidate.molecular_formula == "C9H7N"
    assert candidate.parent_candidate_ids == [base.candidate_id]
    assert (
        candidate.provenance["extension_template_id"] == "pyridine"
    )


@requires_molcano
def test_bounded_fused_core_search_returns_distinct_aromatic_products(
    tmp_path: Path,
) -> None:
    editor = MolHands(state_dir=tmp_path)
    candidates = editor.search_fused_cores(
        seed_template_id="benzene",
        template_ids=["benzene", "pyridine", "thiophene"],
        min_rings=2,
        max_rings=2,
        max_results=8,
        beam_width=8,
        aromatic_only=True,
    )
    assert 3 <= len(candidates) <= 8
    assert len({candidate.smiles_sha256 for candidate in candidates}) == len(candidates)
    assert all(candidate.validation.ring_count == 2 for candidate in candidates)
    assert all(
        candidate.validation.aromatic_ring_count == 2 for candidate in candidates
    )
    assert all(candidate.operation == "search_fused_cores" for candidate in candidates)
    assert all(candidate.provenance["search_path"] for candidate in candidates)


@requires_molcano
def test_cn_and_nonperipheral_site_fusion_are_supported(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    pyridine = editor.templates.get("pyridine")
    pyrrole = editor.templates.get("pyrrole")
    pyridine_edge = next(
        edge for edge in pyridine.fusion_edges if sorted(edge.atoms) == ["C", "N"]
    )
    pyrrole_edge = next(
        edge for edge in pyrrole.fusion_edges if sorted(edge.atoms) == ["C", "N"]
    )

    candidate = editor.fuse_candidate_with_template(
        editor.register_template("pyridine").candidate_id,
        candidate_edge_id=pyridine_edge.edge_id,
        template_id="pyrrole",
        template_edge_id=pyrrole_edge.edge_id,
    )
    assert candidate.canonical_smiles == "c1ccn2cccc2c1"
    assert candidate.validation.aromatic_ring_count == 2

    pyridazine = editor.templates.get("pyridazine")
    bridgehead_edge = next(
        edge
        for edge in pyridazine.fusion_edges
        if edge.anchor_hydrogens == [0, 0]
    )
    nonaromatic = editor.fuse_candidate_with_template(
        editor.register_template("pyridazine").candidate_id,
        candidate_edge_id=bridgehead_edge.edge_id,
        template_id="pyridazine",
        template_edge_id=bridgehead_edge.edge_id,
    )
    assert nonaromatic.validation.ring_count == 2
    assert nonaromatic.validation.aromatic_ring_count == 0

    default_search = MolHands(state_dir=tmp_path / "default-search").search_fused_cores(
        seed_template_id="pyridazine",
        template_ids=["pyridazine"],
        min_rings=2,
        max_rings=2,
        max_results=10,
        beam_width=8,
    )
    assert any(
        candidate.validation.aromatic_ring_count == 0
        for candidate in default_search
    )

    aromatic_search = MolHands(state_dir=tmp_path / "aromatic-search").search_fused_cores(
        seed_template_id="pyridazine",
        template_ids=["pyridazine"],
        min_rings=2,
        max_rings=2,
        max_results=10,
        beam_width=8,
        aromatic_only=True,
    )
    assert all(
        candidate.validation.aromatic_ring_count == candidate.validation.ring_count
        for candidate in aromatic_search
    )

    naphthalene = editor.register_template("naphthalene")
    internal_edge = next(
        edge
        for edge in editor.templates.get("naphthalene").fusion_edges
        if edge.bond_ring_membership == 2
    )
    benzene_edge = editor.templates.get("benzene").fusion_edges[0]
    with pytest.raises(InvalidStructureError, match="could not produce a valid fusion"):
        editor.fuse_candidate_with_template(
            naphthalene.candidate_id,
            candidate_edge_id=internal_edge.edge_id,
            template_id="benzene",
            template_edge_id=benzene_edge.edge_id,
        )


def test_bounded_search_rejects_unsafe_limits(tmp_path: Path) -> None:
    editor = MolHands(state_dir=tmp_path)
    with pytest.raises(InvalidStructureError, match="max_results"):
        editor.search_fused_cores(
            seed_template_id="benzene",
            max_results=1000,
        )


def test_chance_profile_requires_real_backend_configuration(tmp_path: Path) -> None:
    editor = MolHands(
        profile="chance",
        state_dir=tmp_path,
        crem_db=tmp_path / "missing.db",
        enforce_profile=False,
    )
    health = editor.health()
    crem = next(backend for backend in health.backends if backend.name == "crem")
    assert crem.required is True
    assert crem.available is False
    assert health.ready is False

    with pytest.raises(BackendUnavailableError, match="unavailable backends"):
        MolHands(
            profile="chance",
            state_dir=tmp_path / "strict",
            crem_db=tmp_path / "missing.db",
        )


def test_workspace_configuration_selects_profile_database(
    tmp_path: Path,
    monkeypatch,
) -> None:
    general_db = tmp_path / "general.db"
    chance_db = tmp_path / "chance.db"
    general_db.touch()
    chance_db.touch()
    monkeypatch.delenv("MOLHANDS_CREM_DB", raising=False)
    monkeypatch.delenv("MOLHANDS_CHANCE_CREM_DB", raising=False)

    configure_crem_database(tmp_path, general_db, scope="general")
    configure_crem_database(tmp_path, chance_db, scope="chance")

    assert load_state_config(tmp_path).crem_db == str(general_db.resolve())
    assert resolve_crem_database(profile="general", state_dir=tmp_path) == general_db
    assert resolve_crem_database(profile="chance", state_dir=tmp_path) == chance_db


def test_standard_fragment_database_spec_is_pinned() -> None:
    assert STANDARD_CREM_DATABASE.compressed_bytes == 158_942_242
    assert STANDARD_CREM_DATABASE.compressed_md5 == (
        "6bac771ed267af2fca415a1794781500"
    )
    assert STANDARD_CREM_DATABASE.license == "CC-BY-4.0"
    assert "zenodo.org" in STANDARD_CREM_DATABASE.url


def test_dataset_installer_verifies_and_extracts_a_crem_database(
    tmp_path: Path,
) -> None:
    source_editor = MolHands(state_dir=tmp_path / "source")
    source_editor.crem.ensure_database()
    archive = tmp_path / "fixture.db.gz"
    with source_editor.crem.db_path.open("rb") as source, gzip.open(
        archive,
        "wb",
    ) as output:
        output.write(source.read())
    payload = archive.read_bytes()
    spec = CremDatabaseSpec(
        id="test-fixture",
        name=archive.name,
        url=archive.as_uri(),
        doi="test",
        license="test",
        compressed_bytes=len(payload),
        compressed_md5=hashlib.md5(payload, usedforsecurity=False).hexdigest(),
        source="test fixture",
    )

    result = install_standard_crem_database(
        tmp_path / "target-state",
        destination=tmp_path / "installed.db",
        spec=spec,
    )
    assert result.installed is True
    assert Path(result.path).exists()
    assert result.compressed_bytes == len(payload)
    assert result.compressed_bytes < result.uncompressed_bytes
    assert len(result.sha256) == 64
