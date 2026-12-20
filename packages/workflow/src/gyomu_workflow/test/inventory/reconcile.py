from pathlib import Path

from gyomu_infra.logger import logger
from gyomu_python_analysis.analysis.initialize import (
    initialize_project_context,
    initialize_project_from_workspace,
)
from gyomu_python_analysis.project.context import ProjectContext, WorkspaceProject
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_test.inventory.config import load_project_test_file_config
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

    project_root_context_result = initialize_project_context(
        project_root=project_context.project_root,
        source_root=ProjectRelativePath(Path("")),
    )
    if isinstance(project_root_context_result, Failure):
        return project_root_context_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to initialize project root context"
            )
        )
    project_root_context = project_root_context_result.unwrap()

    load_result = load_project_test_file_config(
        project_context=project_context, workspace_context=workspace_context
    )
    if isinstance(load_result, Failure):
        return load_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to load project test file config"
            )
        )
    test_config = load_result.unwrap()
    logger.debug("Source Collect")
    source_result = collect_source_inventory(
        project_context,
        workspace_context,
        source_file_mappings=test_config.source_file_mappings
        if test_config is not None
        else None,
    )

    if isinstance(source_result, Failure):
        return source_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to collect test inventories from source"
            )
        )
    source_inventories = source_result.unwrap()

    logger.debug("Test Collect")
    existing_result = collect_existing_test_inventory(
        workspace_context=workspace_context,
        project_context=project_context,
        project_root_context=project_root_context,
        source_file_mappings=test_config.source_file_mappings
        if test_config is not None
        else None,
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
                independent_test_files=test_config.independent_test_files
                if test_config is not None
                else None,
                excluded_unit_test_targets=test_config.excluded_unit_test_targets
                if test_config is not None
                else (),
            ),
            project_context,
        )
    )
