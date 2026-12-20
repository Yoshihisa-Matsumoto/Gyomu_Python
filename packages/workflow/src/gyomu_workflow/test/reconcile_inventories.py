from gyomu_python_analysis.project.context import ProjectContext, WorkspaceProject
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.utility.fromatting import format_object
from gyomu_test.inventory.reconcile import TestInventoryReconcileResult
from returns.result import Failure

from gyomu_workflow.test.inventory._internal.reconcile import reconcile_package


def reconcile_test_inventories(
    workspace_context: WorkspaceContext,
    workspace_project_context: WorkspaceProject,
    # additional_filename: str | None = None,
) -> None:
    result = reconcile_package(
        workspace_context=workspace_context,
        workspace_project_context=workspace_project_context,
    )
    if isinstance(result, Failure):
        print(format_object(result.failure(), depth=8))
    reconcile_result, project_context = result.unwrap()

    dump_reconcile_result(
        reconcile_result=reconcile_result, project_context=project_context
    )


def dump_reconcile_result(
    reconcile_result: TestInventoryReconcileResult,
    project_context: ProjectContext,
) -> None:
    """Dumps test inventory reconciliation results."""

    mismatch_groups: tuple[tuple[str, str], ...] = (
        ("missing-test-class", "MISSING TEST CLASS"),
        ("unknown-test-class", "UNKNOWN TEST CLASS"),
        ("top-level-test-function", "TOP-LEVEL TEST FUNCTION"),
        ("duplicate-test-class", "DUPLICATE TEST CLASS"),
        ("missing-source-file", "MISSING SOURCE FILE"),
        ("unnecessary-test-file", "DELETE CANDIDATES"),
        ("independent-test-has-source-file", "INVALID INDEPENDENT TEST SETTINGS"),
    )

    mismatches = reconcile_result.mismatches

    summary = "\n".join(
        f"  {label + ':':<27}{sum(m.kind == kind for m in mismatches)}"
        for kind, label in mismatch_groups
    )

    sections: list[str] = []

    for kind, title in mismatch_groups:
        matching_mismatches = [
            mismatch for mismatch in mismatches if mismatch.kind == kind
        ]
        if not matching_mismatches:
            continue

        details: list[str] = []

        for mismatch in matching_mismatches:
            if (
                mismatch.kind == "missing-source-file"
                or mismatch.kind == "independent-test-has-source-file"
            ):
                if mismatch.test_item:
                    details.append(f"  - {mismatch.test_item.test_file_path}")
                elif mismatch.test_case:
                    details.append(f"  - {mismatch.test_case.test_file_path}")
            else:
                if mismatch.source_item is not None:
                    inventory_item = mismatch.source_item
                    target_identity = inventory_item.target_symbol.identity
                    method_part = target_identity.get_declaration_name()
                    target_name = (
                        f"{target_identity.symbol_id}"
                        f"{('::' + method_part) if method_part is not None else ''}"
                    )

                    if kind == "missing-test-class":
                        for test_item in inventory_item.test_items:
                            details.append(
                                f"  - {target_name}\n"
                                f"    Expected: {test_item.test_file_path}"
                                f"::{test_item.test_class_identity.get_symbol_name()}"
                            )
                    elif kind == "duplicate-test-class":
                        if mismatch.test_item is not None:
                            test_item = mismatch.test_item
                            details.append(
                                f"  - {target_identity.symbol_id}\n"
                                f"    Unexpected: {test_item.test_file_path}"
                                f"::{test_item.test_class_identity.get_symbol_name()}"
                            )
                    else:
                        details.append(f"  - {target_identity.symbol_id}")
                elif mismatch.test_item is not None:
                    test_item = mismatch.test_item
                    details.append(
                        f"  - {test_item.test_file_path}"
                        f"::{test_item.test_class_identity.get_symbol_name()}"
                    )
                elif mismatch.test_case is not None:
                    case = mismatch.test_case
                    details.append(
                        f"  - {case.test_file_path}"
                        f"     {case.test_case.test_case_identity.symbol_id}"
                    )
        if details:
            sections.append(f"{title}\n" + "\n".join(details))

    details_output = "\n\n".join(sections)

    print(
        "Test Inventory Reconciliation\n"
        f"Project: {project_context.config.name}\n\n"
        "Summary\n"
        f"{summary}\n"
        f"\n{details_output}\n"
        if details_output
        else (
            "Test Inventory Reconciliation\n"
            f"Project: {project_context.config.name}\n\n"
            "Summary\n"
            f"{summary}\n\n"
            "No mismatches found.\n"
        )
    )
