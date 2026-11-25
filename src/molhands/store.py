"""Persistent candidate and batch storage."""

from __future__ import annotations

import sqlite3
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import RLock

from .chemistry import canonicalize, parse_molecule, smiles_sha256, validate_smiles
from .errors import CandidateNotFoundError, CommitRejectedError, DuplicateCandidateError
from .models import BatchRecord, CandidateRecord, utc_now
from .utils import ensure_parent


class CandidateStore:
    """SQLite-backed candidate registry with atomic batch commits."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        ensure_parent(self.path)
        self._lock = RLock()
        self._initialise()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA busy_timeout=30000")
        connection.execute("PRAGMA foreign_keys=ON")
        return connection

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialise(self) -> None:
        with self._connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS candidates (
                    candidate_id TEXT PRIMARY KEY,
                    smiles_sha256 TEXT NOT NULL UNIQUE,
                    canonical_smiles TEXT NOT NULL,
                    reference_only INTEGER NOT NULL DEFAULT 0,
                    record_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS candidates_hash_idx
                    ON candidates(smiles_sha256);
                CREATE TABLE IF NOT EXISTS batches (
                    batch_id TEXT PRIMARY KEY,
                    record_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS batch_candidates (
                    batch_id TEXT NOT NULL REFERENCES batches(batch_id),
                    candidate_id TEXT NOT NULL REFERENCES candidates(candidate_id),
                    PRIMARY KEY (batch_id, candidate_id)
                );
                CREATE UNIQUE INDEX IF NOT EXISTS batch_candidate_once_idx
                    ON batch_candidates(candidate_id);
                """
            )

    def add(self, record: CandidateRecord) -> CandidateRecord:
        with self._lock, self._connection() as connection:
            row = connection.execute(
                "SELECT candidate_id, record_json FROM candidates WHERE smiles_sha256 = ?",
                (record.smiles_sha256,),
            ).fetchone()
            if row is not None:
                raise DuplicateCandidateError(
                    "candidate structure already exists in the store",
                    existing_candidate_id=str(row["candidate_id"]),
                )
            connection.execute(
                """
                INSERT INTO candidates(
                    candidate_id, smiles_sha256, canonical_smiles,
                    reference_only, record_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    record.candidate_id,
                    record.smiles_sha256,
                    record.canonical_smiles,
                    int(record.reference_only),
                    record.model_dump_json(),
                    record.created_at,
                ),
            )
        return record

    def get(self, candidate_id: str) -> CandidateRecord:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT record_json FROM candidates WHERE candidate_id = ?",
                (candidate_id,),
            ).fetchone()
        if row is None:
            raise CandidateNotFoundError(f"candidate not found: {candidate_id}")
        return CandidateRecord.model_validate_json(row["record_json"])

    def list(self, *, limit: int = 50, include_references: bool = True) -> list[CandidateRecord]:
        sql = "SELECT record_json FROM candidates"
        params: list[object] = []
        if not include_references:
            sql += " WHERE reference_only = 0"
        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(max(1, min(limit, 500)))
        with self._connection() as connection:
            rows = connection.execute(sql, params).fetchall()
        return [CandidateRecord.model_validate_json(row["record_json"]) for row in rows]

    def find_by_hash(self, smiles_sha256_value: str) -> CandidateRecord | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT record_json FROM candidates WHERE smiles_sha256 = ?",
                (smiles_sha256_value,),
            ).fetchone()
        return (
            CandidateRecord.model_validate_json(row["record_json"])
            if row is not None
            else None
        )

    def commit_batch(self, candidate_ids: list[str]) -> BatchRecord:
        if not candidate_ids:
            raise CommitRejectedError("a formal batch must contain at least one candidate")
        unique_ids = list(dict.fromkeys(candidate_ids))
        if len(unique_ids) != len(candidate_ids):
            raise CommitRejectedError("candidate IDs must be unique within a batch")

        with self._lock, self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            placeholders = ",".join("?" for _ in unique_ids)
            rows = connection.execute(
                f"""
                SELECT candidate_id, record_json
                FROM candidates
                WHERE candidate_id IN ({placeholders})
                """,
                unique_ids,
            ).fetchall()
            records_by_id = {
                str(row["candidate_id"]): CandidateRecord.model_validate_json(
                    row["record_json"]
                )
                for row in rows
            }
            missing = [
                candidate_id
                for candidate_id in unique_ids
                if candidate_id not in records_by_id
            ]
            if missing:
                raise CandidateNotFoundError(
                    "candidate not found: " + ", ".join(missing)
                )

            records = [records_by_id[candidate_id] for candidate_id in unique_ids]
            hashes = [record.smiles_sha256 for record in records]
            if len(set(hashes)) != len(hashes):
                raise CommitRejectedError(
                    "a batch may not contain duplicate structures"
                )

            messages: list[str] = []
            for record in records:
                if record.reference_only:
                    messages.append(f"{record.candidate_id} is reference-only")
                current = validate_smiles(record.canonical_smiles)
                if not current.valid:
                    messages.append(
                        f"{record.candidate_id} is invalid: {current.messages}"
                    )
                if current.smiles_sha256 != record.smiles_sha256:
                    messages.append(
                        f"{record.candidate_id} hash changed after validation"
                    )
            if messages:
                raise CommitRejectedError("; ".join(messages))

            committed_rows = connection.execute(
                f"""
                SELECT candidate_id, batch_id
                FROM batch_candidates
                WHERE candidate_id IN ({placeholders})
                """,
                unique_ids,
            ).fetchall()
            if committed_rows:
                prior = ", ".join(
                    f"{row['candidate_id']} (batch {row['batch_id']})"
                    for row in committed_rows
                )
                raise CommitRejectedError(
                    "candidate already appears in a committed batch: " + prior
                )

            batch = BatchRecord(
                batch_id=f"batch_{uuid.uuid4().hex}",
                candidate_ids=unique_ids,
                smiles_sha256=hashes,
            )
            connection.execute(
                "INSERT INTO batches(batch_id, record_json, created_at) VALUES (?, ?, ?)",
                (batch.batch_id, batch.model_dump_json(), batch.committed_at),
            )
            connection.executemany(
                "INSERT INTO batch_candidates(batch_id, candidate_id) VALUES (?, ?)",
                [(batch.batch_id, candidate_id) for candidate_id in unique_ids],
            )
        return batch

    def list_batches(self, *, limit: int = 20) -> list[BatchRecord]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT record_json FROM batches ORDER BY created_at DESC LIMIT ?",
                (max(1, min(limit, 100)),),
            ).fetchall()
        return [BatchRecord.model_validate_json(row["record_json"]) for row in rows]


def record_candidate(
    *,
    canonical_smiles: str,
    operation: str,
    backend: str,
    backend_version: str | None,
    parent_candidate_ids: list[str] | None = None,
    parameters: dict | None = None,
    provenance: dict | None = None,
    reference_only: bool = False,
    candidate_id: str | None = None,
) -> CandidateRecord:
    molecule = parse_molecule(canonical_smiles)
    canonical = canonicalize(molecule)
    validation = validate_smiles(canonical)
    if not validation.valid:
        raise CommitRejectedError(
            "backend produced an invalid structure: " + "; ".join(validation.messages)
        )
    return CandidateRecord(
        candidate_id=candidate_id or f"cand_{uuid.uuid4().hex}",
        canonical_smiles=canonical,
        smiles_sha256=smiles_sha256(canonical),
        molecular_formula=validation.molecular_formula or "",
        validation=validation,
        operation=operation,
        backend=backend,
        backend_version=backend_version,
        parent_candidate_ids=list(parent_candidate_ids or []),
        parameters=dict(parameters or {}),
        provenance=dict(provenance or {}),
        reference_only=reference_only,
        created_at=utc_now(),
    )
