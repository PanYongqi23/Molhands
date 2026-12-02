"""Reproducible downloaders for optional molecular datasets."""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from .models import utc_now


class CremDatabaseSpec(BaseModel):
    id: str
    name: str
    url: str
    doi: str
    license: str
    compressed_bytes: int
    compressed_md5: str
    source: str


STANDARD_CREM_DATABASE = CremDatabaseSpec(
    id="chembl22-sa2-hac12-v0",
    name="chembl22_sa2_hac12.db.gz",
    url=(
        "https://zenodo.org/records/16909329/files/"
        "chembl22_sa2_hac12.db.gz?download=1"
    ),
    doi="10.5281/zenodo.16909329",
    license="CC-BY-4.0",
    compressed_bytes=158_942_242,
    compressed_md5="6bac771ed267af2fca415a1794781500",
    source="CReM precompiled ChEMBL22 fragment database",
)


class DatasetInstallResult(BaseModel):
    spec: CremDatabaseSpec
    path: str
    installed: bool
    compressed_bytes: int
    uncompressed_bytes: int
    sha256: str
    sqlite_version: int
    installed_at: str


def _md5(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _metadata_path(database: Path) -> Path:
    return database.with_suffix(database.suffix + ".meta.json")


def _crem_database_info(database: Path) -> dict[str, Any]:
    try:
        from crem.db import get_db_info
    except ImportError as exc:
        raise RuntimeError(
            "CReM is required to validate a fragment database. "
            'Install the optional backend with `pip install "molhands[crem]"`.'
        ) from exc
    return get_db_info(database)


def _existing_install(database: Path, spec: CremDatabaseSpec) -> DatasetInstallResult | None:
    metadata_path = _metadata_path(database)
    if not database.exists() or not metadata_path.exists():
        return None
    try:
        payload = json.loads(metadata_path.read_text(encoding="utf-8"))
        result = DatasetInstallResult.model_validate(payload)
        if result.spec.id == spec.id and Path(result.path) == database.resolve():
            return result.model_copy(update={"installed": False})
    except (OSError, ValueError, json.JSONDecodeError):
        return None
    return None


def install_standard_crem_database(
    state_dir: str | Path,
    *,
    destination: str | Path | None = None,
    force: bool = False,
    progress: Callable[[str], None] | None = None,
    urlopen: Callable[..., Any] = urllib.request.urlopen,
    spec: CremDatabaseSpec = STANDARD_CREM_DATABASE,
) -> DatasetInstallResult:
    database = Path(destination or Path(state_dir) / "crem_fragments.db").resolve()
    database.parent.mkdir(parents=True, exist_ok=True)

    existing = _existing_install(database, spec)
    if existing is not None and not force:
        return existing
    if database.exists() and not force:
        raise ValueError(
            f"destination already exists without matching install metadata: {database}. "
            "Use force=True only after confirming it is safe to replace."
        )

    archive = database.with_suffix(database.suffix + ".gz.part")
    temporary = database.with_suffix(database.suffix + ".tmp")
    for stale in (archive, temporary):
        stale.unlink(missing_ok=True)

    notify = progress or (lambda _: None)
    notify(f"Downloading {spec.name} ({spec.compressed_bytes / 1_000_000:.1f} MB)")
    try:
        request = urllib.request.Request(
            spec.url,
            headers={"User-Agent": "MolHands dataset installer"},
        )
        with urlopen(request, timeout=120) as response, archive.open("wb") as output:
            shutil.copyfileobj(response, output, length=4 * 1024 * 1024)

        downloaded_bytes = archive.stat().st_size
        if downloaded_bytes != spec.compressed_bytes:
            raise ValueError(
                f"downloaded size {downloaded_bytes} does not match "
                f"expected {spec.compressed_bytes}"
            )
        downloaded_md5 = _md5(archive)
        if downloaded_md5.lower() != spec.compressed_md5.lower():
            raise ValueError(
                f"downloaded MD5 {downloaded_md5} does not match "
                f"expected {spec.compressed_md5}"
            )

        notify("Verifying and extracting the SQLite fragment database")
        digest = hashlib.sha256()
        uncompressed_bytes = 0
        with gzip.open(archive, "rb") as source, temporary.open("wb") as output:
            for chunk in iter(lambda: source.read(4 * 1024 * 1024), b""):
                output.write(chunk)
                digest.update(chunk)
                uncompressed_bytes += len(chunk)

        database_info = _crem_database_info(temporary)
        temporary.replace(database)
        result = DatasetInstallResult(
            spec=spec,
            path=str(database),
            installed=True,
            compressed_bytes=downloaded_bytes,
            uncompressed_bytes=uncompressed_bytes,
            sha256=digest.hexdigest().upper(),
            sqlite_version=int(database_info["version"]),
            installed_at=utc_now(),
        )
        _metadata_path(database).write_text(
            result.model_dump_json(indent=2) + "\n",
            encoding="utf-8",
        )
        archive.unlink(missing_ok=True)
        return result
    except Exception:
        archive.unlink(missing_ok=True)
        temporary.unlink(missing_ok=True)
        raise
