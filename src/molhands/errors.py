"""MolHands exception types."""


class MolHandsError(RuntimeError):
    """Base class for user-facing MolHands failures."""


class InvalidStructureError(MolHandsError):
    """Raised when a structure cannot be parsed, sanitized, or validated."""


class CandidateNotFoundError(MolHandsError):
    """Raised when a candidate ID is not present in the active store."""


class DuplicateCandidateError(MolHandsError):
    """Raised when a generated structure duplicates an existing structure."""

    def __init__(self, message: str, *, existing_candidate_id: str | None = None):
        super().__init__(message)
        self.existing_candidate_id = existing_candidate_id


class BackendUnavailableError(MolHandsError):
    """Raised when a required chemistry backend is unavailable."""


class CommitRejectedError(MolHandsError):
    """Raised when a candidate batch fails transactional validation."""


class OperationFailedError(MolHandsError):
    """Raised when a backend cannot produce a valid candidate."""
