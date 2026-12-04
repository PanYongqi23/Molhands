"""Independent task oracles for molecular edit benchmark submissions."""

from __future__ import annotations

from molhands.chemistry import validate_smiles

from .models import EvaluationResult, Submission, Task


def _canonicalize_structures(structures: list[str]) -> list[str | None]:
    output = []
    for structure in structures:
        report = validate_smiles(structure)
        output.append(report.canonical_smiles if report.valid else None)
    return output


def evaluate_submission(
    task: Task,
    submission: Submission,
    *,
    baseline: str,
) -> EvaluationResult:
    if submission.outcome == "failed":
        return EvaluationResult(
            task_id=task.task_id,
            family=task.family,
            baseline=baseline,
            semantic_success=False,
            status="failed",
            detail=submission.message,
        )

    if task.oracle.kind == "reject":
        if submission.outcome != "rejected":
            canonical = _canonicalize_structures(submission.structures)
            return EvaluationResult(
                task_id=task.task_id,
                family=task.family,
                baseline=baseline,
                semantic_success=False,
                status="wrong_rejection",
                canonical_structures=[value for value in canonical if value],
                detail="the task is infeasible or invalid but a structure was returned",
            )
        error_type = submission.error_type or ""
        error_matches = (
            error_type in task.oracle.expected_error_types
            if task.oracle.require_error_type
            else bool(error_type or submission.message)
        )
        message = submission.message or ""
        message_matches = all(
            fragment.casefold() in message.casefold()
            for fragment in task.oracle.expected_error_contains
        )
        if task.oracle.expected_error_any_contains:
            message_matches = message_matches and any(
                fragment.casefold() in message.casefold()
                for fragment in task.oracle.expected_error_any_contains
            )
        success = error_matches and message_matches
        return EvaluationResult(
            task_id=task.task_id,
            family=task.family,
            baseline=baseline,
            semantic_success=success,
            status="success" if success else "rejection_mismatch",
            detail=None if success else "the rejection type or message did not match",
        )

    if submission.outcome != "structure" or not submission.structures:
        return EvaluationResult(
            task_id=task.task_id,
            family=task.family,
            baseline=baseline,
            semantic_success=False,
            status="invalid",
            detail="no molecular structure was submitted",
        )

    canonical = _canonicalize_structures(submission.structures)
    valid = [value for value in canonical if value is not None]
    if not valid:
        return EvaluationResult(
            task_id=task.task_id,
            family=task.family,
            baseline=baseline,
            semantic_success=False,
            status="invalid",
            detail="none of the submitted structures passed validation",
        )
    success = any(value in task.oracle.expected_smiles for value in valid)
    return EvaluationResult(
        task_id=task.task_id,
        family=task.family,
        baseline=baseline,
        semantic_success=success,
        status="success" if success else "valid_but_wrong",
        canonical_structures=valid,
    )
