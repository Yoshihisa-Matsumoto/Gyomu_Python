from pathlib import Path

from gyomu_python_analysis.analysis.initialize import get_project_root_context
from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.project.context import WorkspaceProject
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_code.insertion import get_import_insertion_line
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.protocols.interaction import InteractionExecutor
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
)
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
            "duplicate-test-class",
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


def _group_missing_test_classes_by_file(
    mismatches: tuple[TestInventoryMismatch, ...],
) -> dict[ProjectRelativePath, list[TestInventoryMismatch]]:
    result: dict[ProjectRelativePath, list[TestInventoryMismatch]] = {}
    for mismatch in mismatches:
        if mismatch.kind == "missing-test-class" and mismatch.test_item:
            result.setdefault(mismatch.test_item.test_file_path, []).append(mismatch)
    return result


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

    missing_class_by_file = _group_missing_test_classes_by_file(
        mismatches=reconcile_result.mismatches
    )

    for test_file in missing_class_by_file:
        test_file_full_path = project_context.project_root / test_file
        mismatches = missing_class_by_file[test_file]
        test_file_analysis: FileAnalysisContext | None = None

        update_file_lines: list[str] = []

        if test_file_full_path.exists():
            project_root_context = get_project_root_context(
                project_context=project_context
            )
            test_analysis_result = load_file_analysis_context(
                context=project_root_context, file_path=test_file
            )
            if isinstance(test_analysis_result, Failure):
                return test_analysis_result

            test_file_analysis = test_analysis_result.unwrap()

        for mismatch in mismatches:
            class_identity = (
                mismatch.test_item.test_class_identity
                if mismatch.test_item is not None
                else None
            )
            exising_class_symbol = (
                test_file_analysis.metadata.symbols.get(class_identity)
                if test_file_analysis is not None and class_identity is not None
                else None
            )
            existing_class_location = (
                exising_class_symbol.location
                if exising_class_symbol is not None
                else None
            )

            if test_file_analysis is not None:
                update_file_lines.extend(test_file_analysis.source_lines)
                last_line = get_import_insertion_line(test_file_analysis)

    return Success(None)
