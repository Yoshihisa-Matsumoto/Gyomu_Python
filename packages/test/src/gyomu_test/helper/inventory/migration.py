from gyomu_infra.filesystem.file_io import write_json
from gyomu_infra.logger import logger
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.cls import resolve_class_analysis
from gyomu_schema.schemas.config.test.model_defaults import (
    ModelDefault,
    ModelDefaults,
    ParameterDefault,
)
from gyomu_schema.schemas.python.types import PythonPath
from gyomu_schema.schemas.testing.helper import HelperFileInventory
from gyomu_schema.utility.fromatting import format_object
from returns.result import Failure, Success

from gyomu_test.helper.inventory.existing import collect_existing_helper_inventory
from gyomu_test.helper.inventory.expected import get_model_kind
from gyomu_test.helper.inventory.path import get_default_config_path


def assemble_model_defaults(
    file_inventory: HelperFileInventory,
    model_defaults_by_module: dict[PythonPath, list[ModelDefault]],
    project_context: ProjectContext,
    workspace: WorkspaceContext,
) -> None:
    """Assemble model default values from file inventory.

    Assembles model default values from file inventory and populates the provided
    dictionary.

    Args:
        file_inventory (HelperFileInventory): File inventory containing helper
            configurations.
        model_defaults_by_module (dict[PythonPath, list[ModelDefault]]): Dictionary
            mapping Python paths to lists of model defaults.
        project_context (ProjectContext): Project context information.
        workspace (WorkspaceContext): Workspace context information.

    Returns:
        None: None
    """
    for inventory in file_inventory.items:
        model_class_name = inventory.target_identity.get_symbol_name()
        model_path = inventory.target_identity.get_module_name()
        model_default_list = model_defaults_by_module.setdefault(model_path, [])

        class_result = resolve_class_analysis(
            declaration_identity=inventory.target_identity, workspace_context=workspace
        )
        if isinstance(class_result, Failure):
            logger.error_object(class_result.failure())
        assert isinstance(class_result, Success)
        file_analysis, symbol = class_result.unwrap()
        model_kind_result = get_model_kind(
            symbol=symbol,
            module=file_analysis.analysis,
            project_context=project_context,
            workspace=workspace,
        )
        assert isinstance(model_kind_result, Success)
        model_kind = model_kind_result.unwrap()
        if model_kind is not None:
            invalid_parameters: list[str] = []
            parameters: list[ParameterDefault] = []
            for parameter in inventory.parameters:
                if parameter.default is None:
                    invalid_parameters.append(parameter.name)

                parameters.append(
                    ParameterDefault(name=parameter.name, value=parameter.default)
                )

            if invalid_parameters:
                logger.warning(
                    message=(
                        f"helper for {inventory.target_identity.symbol_id} "
                        "has parameters without default values: "
                        f"{format_object(invalid_parameters)}"
                    )
                )
            class_default = ModelDefault(
                symbol_name=model_class_name, parameters=tuple(parameters)
            )
            model_default_list.append(class_default)


def migrate(
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
) -> None:
    """Migrate existing helper inventory.

    Migrates existing helper inventory by collecting existing inventories and assembling
    model defaults.

    Args:
        workspace_context (WorkspaceContext): Workspace context information.
        project_context (ProjectContext): Project context information.

    Returns:
        None: None
    """

    existing_result = collect_existing_helper_inventory(
        workspace_context=workspace_context,
        target_project=project_context,
    )
    if isinstance(existing_result, Failure):
        logger.error_object(existing_result.failure(), depth=6)
    assert isinstance(existing_result, Success)
    existings = existing_result.unwrap()
    # logger.error_object(existings, depth=8)
    model_defaults_by_module: dict[PythonPath, list[ModelDefault]] = {}
    for existing in existings:
        assemble_model_defaults(
            existing,
            model_defaults_by_module=model_defaults_by_module,
            project_context=project_context,
            workspace=workspace_context,
        )
        for python_path in model_defaults_by_module:
            module_defaults = ModelDefaults(
                models=tuple(model_defaults_by_module[python_path])
            )
            file_path = get_default_config_path(
                python_path=python_path, project_context=project_context
            )
            write_result = write_json(
                path=file_path, value=module_defaults, value_type=ModelDefaults
            )
            assert isinstance(write_result, Success)
