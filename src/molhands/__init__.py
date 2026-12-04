"""MolHands: reliable molecular structure operations for AI agents."""

from .editor import MolHands
from .models import BatchRecord, CandidateRecord, ValidationReport

__all__ = ["BatchRecord", "CandidateRecord", "MolHands", "ValidationReport"]
__version__ = "0.3.0a1"
