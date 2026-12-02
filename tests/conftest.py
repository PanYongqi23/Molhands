from __future__ import annotations

from pathlib import Path

import pytest

from molhands import MolHands


@pytest.fixture(scope="session")
def chance_crem_db(tmp_path_factory: pytest.TempPathFactory) -> Path:
    pytest.importorskip("crem")
    editor = MolHands(state_dir=tmp_path_factory.mktemp("crem-db"))
    editor.crem.ensure_database()
    return editor.crem_db
