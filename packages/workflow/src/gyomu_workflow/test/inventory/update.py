from pathlib import Path

from gyomu_python_analysis.project.context import WorkspaceProject
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.protocols.interaction import InteractionExecutor
from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath
from gyomu_test.inventory.reconcile import (
    TestInventoryMismatch,
    TestInventoryMismatchKind,
)
from returns.result import Failure, Result, Success

from gyomu_workflow.test.inventory._internal.reconcile import reconcile_package


def _get_identity_label(identity: DeclarationIdentity) -> str:
    symbol_name = identity.get_symbol_name()
    method = identity.get_declaration_name()
    if method is not None:
        return f"{symbol_name}::{method}"
    return symbol_name


def _validate_reconcile_result(
    mismatches: tuple[TestInventoryMismatch, ...],
) -> Result[None, GyomuError]:
    is_valid: bool = True
    errors: dict[ProjectRelativePath, dict[TestInventoryMismatchKind, list[str]]] = {}
    for mismatch in mismatches:
        if mismatch.kind in [
            "independent-test-has-source-file",
            "missing-source-file",
            "unknown-test-class",
            "unnecessary-test-file",
            "top-level-test-function",
        ]:
            is_valid = False
            if mismatch.test_case is not None:
                patterns = errors.setdefault(mismatch.test_case.test_file_path, {})
                pattern = patterns.setdefault(mismatch.kind, [])
                pattern.append(
                    _get_identity_label(mismatch.test_case.test_case.test_case_identity)
                )
            elif mismatch.test_item is not None:
                patterns = errors.setdefault(mismatch.test_item.test_file_path, {})
                pattern = patterns.setdefault(mismatch.kind, [])
                pattern.append(
                    _get_identity_label(mismatch.test_item.test_class_identity)
                )

        else:
            pass
    if is_valid:
        return Success(None)
    return Failure(
        GyomuError(
            message="unknown items to resolve before proceed in test inventories",
            operation="Test Inventory Reconcile",
            domain="Test Inventory",
            reason="invalid_input",
            details={"errors": errors},
        )
    )


def update_test_inventories(
    workspace_context: WorkspaceContext,
    workspace_project_context: WorkspaceProject,
    interaction: InteractionExecutor[str, Path],
) -> Result[None, GyomuError]:
    result = reconcile_package(
        workspace_context=workspace_context,
        workspace_project_context=workspace_project_context,
    )
    if isinstance(result, Failure):
        return result
    reconcile_result, project_context = result.unwrap()
    validation_result = _validate_reconcile_result(
        mismatches=reconcile_result.mismatches
    )
    if isinstance(validation_result, Failure):
        return validation_result

    return Success(None)
