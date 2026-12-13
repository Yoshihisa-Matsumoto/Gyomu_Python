from gyomu_python_analysis.analysis.initialize import (
    initialize_project_from_workspace,
)
from gyomu_python_analysis.project.context import ProjectContext, WorkspaceProject
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.error.gyomu import GyomuError
from gyomu_test.inventory.existing import collect_existing_test_inventory
from gyomu_test.inventory.expected import collect_source_inventory
from gyomu_test.inventory.reconcile import TestInventoryReconcileResult, reconcile
from returns.result import Failure, Result, Success

from gyomu_workflow.test.helpers._internal.error import wrap_gyomu_error


def reconcile_package(
    workspace_context: WorkspaceContext,
    workspace_project_context: WorkspaceProject,
) -> Result[tuple[TestInventoryReconcileResult, ProjectContext], GyomuError]:

    project_context = initialize_project_from_workspace(
        workspace_path=workspace_context.workspace_root.path,
        project=workspace_project_context,
    )
    source_result = collect_source_inventory(project_context, workspace_context)

    if isinstance(source_result, Failure):
        return source_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to collect test inventories from source"
            )
        )
    source_inventories = source_result.unwrap()

    existing_result = collect_existing_test_inventory(
        workspace_context=workspace_context,
        project_context=project_context,
    )

    if isinstance(existing_result, Failure):
        return existing_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to gather existing test inventories"
            )
        )
    existing = existing_result.unwrap()

    return Success(
        (
            reconcile(
                existing=existing,
                expected=source_inventories,
                project_root_path=project_context.project_root,
            ),
            project_context,
        )
    )
