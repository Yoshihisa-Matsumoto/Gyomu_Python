from pathlib import Path

from gyomu_config.manager import ConfigManager
from gyomu_infra.filesystem.file_io import (
    move_file,
)
from gyomu_infra.logger import logger
from gyomu_python_analysis.path.conversion import source_relative_path_to_python_path
from gyomu_python_analysis.project.context import ProjectContext, WorkspaceProject
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.tools.ruff.check import (
    format_file,
)
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.protocols.interaction import InteractionExecutor
from gyomu_schema.schemas.python.types import SourceRelativePath, WorkspaceRelativePath
from gyomu_schema.schemas.testing.helper import (
    HelperInventoryItem,
    HelperUpdate,
)
from gyomu_test.helper.inventory.config import (
    get_helper_file_path,
)
from gyomu_test.helper.inventory.update import update_helper_file
from returns.result import Failure, Result, Success

from gyomu_workflow.test.helpers._internal.error import wrap_gyomu_error
from gyomu_workflow.test.helpers._internal.prepare import (
    prepare_helper_file_for_update,
)
from gyomu_workflow.test.helpers._internal.reconcile import reconcile_package
from gyomu_workflow.test.helpers._internal.resolve import resolve_helper_inventory_item
from gyomu_workflow.test.helpers._internal.validate import validate_helper_files


def update_helper_inventories(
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
    # print(format_object(reconcile_result, depth=8))
    config_manager: ConfigManager = ConfigManager()
    if reconcile_result.create:
        create_result = _create_helper_inventory(
            create=reconcile_result.create,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )
        if isinstance(create_result, Failure):
            return create_result

    if reconcile_result.delete_candidates:
        for item in reconcile_result.delete_candidates:
            logger.warning(
                message=(
                    f"{item.function_name} for {item.target_identity.symbol_id} "
                    "is not appropriate candiate. Please check"
                )
            )
    if reconcile_result.update:
        update_result = _update_helper_inventory(
            update=reconcile_result.update,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )
        if isinstance(update_result, Failure):
            return update_result

    if reconcile_result.create or reconcile_result.update:
        validation_result = validate_helper_files(
            workspace_context=workspace_context, project_context=project_context
        )
        if isinstance(validation_result, Failure):
            return validation_result

    return Success(None)


def _resolve_and_update_helper_inventory_item(
    expected_item: HelperInventoryItem,
    existing_item: HelperInventoryItem | None,
    resolve_existing_item: HelperInventoryItem | None,
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    config_manager: ConfigManager,
    interaction: InteractionExecutor[str, Path],
) -> Result[None, GyomuError]:
    resolve_result = resolve_helper_inventory_item(
        expected_item=expected_item,
        workspace_context=workspace_context,
        project_context=project_context,
        config_manager=config_manager,
        interaction=interaction,
        existing_item=resolve_existing_item,
    )
    if isinstance(resolve_result, Failure):
        return resolve_result
    model_default, referenced_types = resolve_result.unwrap()
    # print(format_object(referenced_types, depth=5))

    helper_file_result = get_helper_file_path(
        model_identity=expected_item.target_identity, project_context=project_context
    )
    if isinstance(helper_file_result, Failure):
        return helper_file_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to get helper file path"
            )
        )
    helper_file_full_path = helper_file_result.unwrap()

    prepare_result = prepare_helper_file_for_update(
        helper_file_full_path=helper_file_full_path,
        project_context=project_context,
        workspace_context=workspace_context,
    )
    if isinstance(prepare_result, Failure):
        return prepare_result

    temp_file_project_relative_path = prepare_result.unwrap()
    helper_file_python_path = source_relative_path_to_python_path(
        path=SourceRelativePath(
            helper_file_full_path.relative_to(
                workspace_context.root_project_context.project_root
            )
        )
    )
    temp_file_python_path = source_relative_path_to_python_path(
        path=SourceRelativePath(temp_file_project_relative_path)
    )

    update_file_result = update_helper_file(
        helper_file_path=temp_file_project_relative_path,
        expected_item=expected_item,
        workspace_context=workspace_context,
        model_default=model_default,
        referenced_types=referenced_types,
        existing_item=existing_item,
        exclude_python_paths=(temp_file_python_path, helper_file_python_path),
    )
    if isinstance(update_file_result, Failure):
        return update_file_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to update helper file"
            )
        )

    format_result = format_file(
        workspace_relative_file_path=WorkspaceRelativePath(
            temp_file_project_relative_path
        ),
        workspace_context=workspace_context,
    )
    if isinstance(format_result, Failure):
        return format_result.alt(
            lambda error: wrap_gyomu_error(error=error, message="fail to format file")
        )

    temp_file_full_path = (
        workspace_context.root_project_context.project_root
        / temp_file_project_relative_path
    )
    move_result = move_file(
        source_file=temp_file_full_path, destination_file=helper_file_full_path
    )
    if isinstance(move_result, Failure):
        return move_result.alt(
            lambda error: wrap_gyomu_error(error=error, message="fail to move file")
        )
    return Success(None)
    # return _validate_helper_file(
    #     helper_file_path=helper_file_path,
    #     workspace_context=workspace_context,
    #     project_context=project_context,
    # )


def _create_helper_inventory_item(
    expected_item: HelperInventoryItem,
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    config_manager: ConfigManager,
    interaction: InteractionExecutor[str, Path],
) -> Result[None, GyomuError]:
    return _resolve_and_update_helper_inventory_item(
        expected_item=expected_item,
        existing_item=None,
        resolve_existing_item=None,
        workspace_context=workspace_context,
        project_context=project_context,
        config_manager=config_manager,
        interaction=interaction,
    )


def _create_helper_inventory(
    create: tuple[HelperInventoryItem, ...],
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    config_manager: ConfigManager,
    interaction: InteractionExecutor[str, Path],
) -> Result[None, GyomuError]:
    for create_item in create:
        item_result = _create_helper_inventory_item(
            expected_item=create_item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )
        if isinstance(item_result, Failure):
            return item_result

    return Success(None)


def _update_helper_inventory_item(
    item: HelperUpdate,
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    config_manager: ConfigManager,
    interaction: InteractionExecutor[str, Path],
) -> Result[None, GyomuError]:
    resolve_existing_item = (
        None
        if item.existing.function_name != item.expected.function_name
        else item.existing
    )

    return _resolve_and_update_helper_inventory_item(
        expected_item=item.expected,
        existing_item=item.existing,
        resolve_existing_item=resolve_existing_item,
        workspace_context=workspace_context,
        project_context=project_context,
        config_manager=config_manager,
        interaction=interaction,
    )


def _update_helper_inventory(
    update: tuple[HelperUpdate, ...],
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    config_manager: ConfigManager,
    interaction: InteractionExecutor[str, Path],
) -> Result[None, GyomuError]:
    for update_item in update:
        print(f"--Update: {update_item.existing.function_name}")
        item_result = _update_helper_inventory_item(
            item=update_item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )
        if isinstance(item_result, Failure):
            return item_result

    return Success(None)
