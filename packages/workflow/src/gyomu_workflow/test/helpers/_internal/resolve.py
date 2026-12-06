from pathlib import Path

from gyomu_config.manager import ConfigManager
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.models import ReferencedType
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.protocols.interaction import InteractionExecutor
from gyomu_schema.schemas.config.test.model_defaults import (
    ModelDefault,
    Parameter,
    ParameterDefault,
)
from gyomu_schema.schemas.python.module import ModuleAnalysis
from gyomu_schema.schemas.testing.helper import (
    HelperInventoryItem,
    ParameterInfo,
)
from gyomu_test.helper.defaults.referenced_types import (
    aggregate_referenced_types,
    deduplicate_referenced_types,
)
from gyomu_test.helper.defaults.requirements import (
    ConfiguredParameterDefault,
    MissingParameterDefault,
    ResolvedParameterDefault,
    is_supported_primitive_parameter_type,
    resolve_function_parameter_default,
    resolve_primitive_parameter_type,
)
from gyomu_test.helper.inventory.update_default import update_model_default
from returns.result import Failure, Result, Success

from gyomu_workflow.test.helpers._internal.direct import define_direct_parameter
from gyomu_workflow.test.helpers._internal.document import define_document_parameter
from gyomu_workflow.test.helpers._internal.error import wrap_gyomu_error
from gyomu_workflow.test.helpers._internal.models import (
    DefaultPrimitiveLiteralTypeParameterContext,
    DefaultTypeParameterContext,
)


def _should_save_existing_parameter_as_type_default(
    existing_parameter_default: Parameter | None,
    parameter: ConfiguredParameterDefault
    | ResolvedParameterDefault
    | MissingParameterDefault,
) -> bool:
    """Determine whether an existing parameter default should be saved as a type
    default.
    """
    if existing_parameter_default is None:
        return False
    if isinstance(parameter, ConfiguredParameterDefault):
        return False
    elif isinstance(parameter, ResolvedParameterDefault):
        return existing_parameter_default != parameter.default
    else:
        return False


def _define_helper_inventory_parameter(
    inventory: HelperInventoryItem,
    module_analysis: ModuleAnalysis,
    parameter_info: ParameterInfo,
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    config_manager: ConfigManager,
    interaction: InteractionExecutor[str, Path],
    existing_parameter_info: ParameterInfo | None,
) -> Result[tuple[ParameterDefault, tuple[ReferencedType, ...]], GyomuError]:
    """Define a helper inventory parameter by resolving its default value and types."""

    parameter_result = resolve_function_parameter_default(
        inventory=inventory,
        parameter_info=parameter_info,
        module_analysis=module_analysis,
        workspace_context=workspace_context,
        project_context=project_context,
        config_manager=config_manager,
    )
    if isinstance(parameter_result, Failure):
        return parameter_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to resolve function parameters"
            )
        )

    parameter, resolved_types = parameter_result.unwrap()
    # print(type(parameter).__name__)
    # print(format_object(parameter, depth=4))
    # print(f"resolve_function_parameter_default resolved_types: {len(resolved_types)}")

    existing_parameter_default = (
        existing_parameter_info.default if existing_parameter_info is not None else None
    )
    # if (
    #     _should_save_existing_parameter_as_type_default(
    #         existing_parameter_default=existing_parameter_default, parameter=parameter
    #     )
    #     and existing_parameter_default is not None
    # ):
    #     save_parameter_result = configure_type_parameter_default(
    #         existing_parameter_default=existing_parameter_default,
    #         resolved_types=resolved_types,
    #         expected_parameter_info=parameter_info,
    #         workspace_context=workspace_context,
    #         project_context=project_context,
    #         interaction=interaction,
    #     )
    #     if isinstance(save_parameter_result, Failure):
    #         return save_parameter_result

    if isinstance(parameter, ConfiguredParameterDefault):
        return Success(
            (
                ParameterDefault(
                    name=parameter.parameter.name,
                    value=existing_parameter_default
                    if existing_parameter_default is not None
                    else parameter.parameter.default,
                ),
                resolved_types,
            )
        )
    elif isinstance(parameter, ResolvedParameterDefault):
        return Success(
            (
                ParameterDefault(
                    name=parameter.parameter.name,
                    value=existing_parameter_default
                    if existing_parameter_default is not None
                    else parameter.default,
                ),
                resolved_types,
            )
        )
    else:
        parameter_context = DefaultTypeParameterContext(
            model_identity=inventory.target_identity,
            parameter=parameter,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
        )
        resolve_result = resolve_primitive_parameter_type(parameter=parameter)
        # print(format_object(resolve_result, depth=8))
        if existing_parameter_default is None:
            if resolve_result is not None:
                parameter_context = DefaultPrimitiveLiteralTypeParameterContext(
                    model_identity=inventory.target_identity,
                    parameter=parameter,
                    workspace_context=workspace_context,
                    project_context=project_context,
                    config_manager=config_manager,
                    resolved_type=resolve_result[1],
                )
                if is_supported_primitive_parameter_type(
                    parameter_type_name=resolve_result[0],
                ):
                    define_parameter_result = define_direct_parameter(
                        parameter_context=parameter_context,
                        interaction=interaction,
                    )
                else:
                    define_parameter_result = define_document_parameter(
                        parameter_context=parameter_context, interaction=interaction
                    )
            else:
                define_parameter_result = define_document_parameter(
                    parameter_context=parameter_context, interaction=interaction
                )
            if isinstance(define_parameter_result, Failure):
                return define_parameter_result
            resolved = define_parameter_result.unwrap()

            return Success(
                (
                    ParameterDefault(
                        name=resolved.parameter.name,
                        value=resolved.default,
                    ),
                    resolved_types + resolved.referenced_types,
                )
            )
        else:
            return Success(
                (
                    ParameterDefault(
                        name=parameter.parameter.name,
                        value=existing_parameter_default,
                    ),
                    resolved_types,
                )
            )


def resolve_helper_inventory_item(
    expected_item: HelperInventoryItem,
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    config_manager: ConfigManager,
    interaction: InteractionExecutor[str, Path],
    existing_item: HelperInventoryItem | None,
) -> Result[tuple[ModelDefault, tuple[ReferencedType, ...]], GyomuError]:
    """Resolve a helper inventory item by analyzing its parameters and updating model
    defaults.
    """
    cache_result = workspace_context.find_file_analysis_context(
        target_identity=expected_item.target_identity
    )
    if isinstance(cache_result, Failure):
        return cache_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to get file analysis"
            )
        )
    search_result = cache_result.unwrap()
    if search_result is None:
        return Failure(
            GyomuError(
                "file analysis is not found",
                operation="create helper inventory",
                domain="test",
                reason="unexpected",
            )
        )
    module_analysis = search_result[0].analysis

    create_parameters: list[ParameterDefault] = []
    referenced_types: list[ReferencedType] = []

    for parameter_info in expected_item.parameters:
        existing_parameter_info = (
            next(
                (
                    item
                    for item in existing_item.parameters
                    if item.name == parameter_info.name
                    and item.parameter_type.text == parameter_info.parameter_type.text
                ),
                None,
            )
            if existing_item is not None
            else None
        )
        # print(f"{parameter_info.name}: {parameter_info.parameter_type.text}")
        parameter_result = _define_helper_inventory_parameter(
            inventory=expected_item,
            module_analysis=module_analysis,
            parameter_info=parameter_info,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_parameter_info=existing_parameter_info,
        )
        if isinstance(parameter_result, Failure):
            return parameter_result
        parameter, ref_type = parameter_result.unwrap()
        create_parameters.append(parameter)
        # print(f"Name: {parameter.name} ref_type count: {len(ref_type)}")
        # for ref in ref_type:
        #     print(
        #         ref.symbol.identity.symbol_id
        #         if isinstance(ref, SymbolType)
        #         else ref.symbol_id
        #     )
        if parameter.value is not None:
            aggregate_result = aggregate_referenced_types(
                parameter=parameter.value,
                referenced_types=referenced_types,
                workspace_context=workspace_context,
            )
            if isinstance(aggregate_result, Failure):
                return aggregate_result.alt(
                    lambda error: wrap_gyomu_error(
                        error=error, message="fail to analyze type of parameter"
                    )
                )
        referenced_types.extend(ref_type)
    model_default: ModelDefault = ModelDefault(
        symbol_name=expected_item.target_identity.get_symbol_name(),
        parameters=tuple(create_parameters),
    )
    update_result = update_model_default(
        project_context=project_context,
        target_identity=expected_item.target_identity,
        model_default=model_default,
    )
    if isinstance(update_result, Failure):
        return update_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to update function parameter"
            )
        )
    # print(format_object(referenced_types, depth=8))
    unique_ref_types = deduplicate_referenced_types(referenced_types=referenced_types)

    return Success((model_default, unique_ref_types))
