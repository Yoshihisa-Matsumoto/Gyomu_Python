from pathlib import Path

from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.resolve.models import ReferencedType, SymbolType
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.protocols.interaction import InteractionExecutor
from gyomu_schema.schemas.interaction.request import (
    InteractionRequest,
    InteractionSelectRequest,
    SelectionOption,
)
from gyomu_schema.schemas.interaction.result import InteractionCancelled
from gyomu_test.helper.defaults.load import (
    load_project_symbol_parameter_default_config,
    load_workspace_primitive_parameter_default_config,
    load_workspace_symbol_parameter_default_config,
)
from gyomu_test.helper.defaults.models import (
    PrimitiveDefaultConfigContext,
    SymbolDefaultConfigContext,
)
from returns.result import Failure, Result, Success

from gyomu_workflow.test.helpers._internal.error import wrap_gyomu_error
from gyomu_workflow.test.helpers._internal.models import (
    DefaultPrimitiveLiteralTypeConfigPlaceContext,
    DefaultPrimitiveLiteralTypeParameterContext,
    DefaultTypeConfigPlaceContext,
    DefaultTypeParameterContext,
)


class ConfigPlaceSelectionProvider:
    """Provides selection options for configuration save placement based on the given
    type context.
    """

    def create_selections(
        self, context: DefaultTypeConfigPlaceContext
    ) -> Result[
        tuple[SelectionOption[WorkspaceContext | ProjectContext], ...], GyomuError
    ]:
        """Creates selection options for configuration placement based on the context.

        Args:
            context (DefaultTypeConfigPlaceContext): The type configuration place
                context.

        Returns:
            Result[tuple[SelectionOption[WorkspaceContext | ProjectContext], ...],
                GyomuError]: A result containing a tuple of selection options for
                workspace or project contexts, or a GyomuError.
        """
        selections: list[SelectionOption[WorkspaceContext | ProjectContext]] = []

        selections.append(
            SelectionOption[WorkspaceContext | ProjectContext](
                label="Workspace Root", value=context.workspace_context
            )
        )
        selections.append(
            SelectionOption[WorkspaceContext | ProjectContext](
                label=f"Test Project: {context.test_project_context.config.name}",
                value=context.test_project_context,
            )
        )
        if (
            not isinstance(context, DefaultPrimitiveLiteralTypeConfigPlaceContext)
            and context.model_project_context is not None
        ):
            selections.append(
                SelectionOption[WorkspaceContext | ProjectContext](
                    label=f"Model Project: {context.model_project_context.config.name}",
                    value=context.model_project_context,
                )
            )
        return Success(tuple(selections))


def _build_config_place_selection_request(
    context: DefaultTypeConfigPlaceContext,
) -> InteractionRequest[
    str,
    Path,
    DefaultTypeConfigPlaceContext,
    WorkspaceContext | ProjectContext,
]:
    """Builds an interaction request for selecting where to save the configuration.

    Args:
        context (DefaultTypeConfigPlaceContext): The type configuration place context.

    Returns:
        InteractionRequest[str, Path, DefaultTypeConfigPlaceContext, WorkspaceContext |
            ProjectContext]: An interaction request for selecting the configuration
            place.
    """
    return InteractionSelectRequest[
        DefaultTypeConfigPlaceContext, WorkspaceContext | ProjectContext
    ](
        instruction=(
            "Please choose where to save for "
            f"{context.parameter.name}:"
            f"{context.parameter.parameter_type.text}"
        ),
        context=context,
        selection_provider=ConfigPlaceSelectionProvider(),
    )


def select_config_place_to_save(
    context: DefaultTypeConfigPlaceContext,
    interaction: InteractionExecutor[str, Path],
) -> Result[tuple[WorkspaceContext, ProjectContext | None] | None, GyomuError]:
    """Executes an interaction to select the configuration place to save.

    Args:
        context (DefaultTypeConfigPlaceContext): The type configuration place context.
        interaction (InteractionExecutor[str, Path]): The interaction executor for
            handling prompts.

    Returns:
        Result[tuple[WorkspaceContext, ProjectContext | None] | None, GyomuError]: A
            result containing a tuple of workspace context and optional project context,
            or None if cancelled, or a GyomuError.
    """
    request = _build_config_place_selection_request(context)
    interaction_result = interaction.execute(request=request)
    if isinstance(interaction_result, Failure):
        return interaction_result
    reaction = interaction_result.unwrap()
    if isinstance(reaction, InteractionCancelled):
        return Success(None)
    project_context = (
        reaction.value if isinstance(reaction.value, ProjectContext) else None
    )
    return Success((context.workspace_context, project_context))


def has_workspace_primitive_type_parameter_default_config(
    parameter_context: DefaultPrimitiveLiteralTypeParameterContext,
) -> Result[bool, GyomuError]:
    """Checks whether a workspace primitive type parameter default configuration exists.

    Args:
        parameter_context (DefaultPrimitiveLiteralTypeParameterContext): The primitive
            literal type parameter context.

    Returns:
        Result[bool, GyomuError]: A result containing a boolean indicating whether a
            workspace primitive type parameter default config exists, or a GyomuError.
    """

    primitive_literal = parameter_context.resolved_type
    primitive_context: PrimitiveDefaultConfigContext = PrimitiveDefaultConfigContext(
        type_default=primitive_literal,
        workspace_context=parameter_context.workspace_context,
        project_context=parameter_context.project_context,
    )
    load_result = load_workspace_primitive_parameter_default_config(
        context=primitive_context, config_manager=parameter_context.config_manager
    )
    if isinstance(load_result, Failure):
        return load_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to load type parameter"
            )
        )
    return Success(load_result.unwrap() is not None)


def has_workspace_symbol_type_parameter_default_config(
    parameter_context: DefaultTypeParameterContext, resolved_type: ReferencedType
) -> Result[bool, GyomuError]:
    """Checks whether a workspace symbol type parameter default configuration exists.

    Args:
        parameter_context (DefaultTypeParameterContext): The type parameter context.
        resolved_type (ReferencedType): The resolved reference type.

    Returns:
        Result[bool, GyomuError]: A result containing a boolean indicating whether a
            workspace symbol type parameter default config exists, or a GyomuError.
    """

    symbol_context: SymbolDefaultConfigContext = SymbolDefaultConfigContext(
        type_default=resolved_type,
        workspace_context=parameter_context.workspace_context,
        project_context=parameter_context.project_context,
    )
    load_result = load_workspace_symbol_parameter_default_config(
        context=symbol_context, config_manager=parameter_context.config_manager
    )
    if isinstance(load_result, Failure):
        return load_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to load type parameter"
            )
        )
    return Success(load_result.unwrap() is not None)


def has_model_project_symbol_type_parameter_default_config(
    parameter_context: DefaultTypeParameterContext, resolved_type: SymbolType
) -> Result[tuple[bool, ProjectContext], GyomuError]:
    """Checks whether a model project symbol type parameter default configuration
    exists.

    Args:
        parameter_context (DefaultTypeParameterContext): The type parameter context.
        resolved_type (SymbolType): The symbol type.

    Returns:
        Result[tuple[bool, ProjectContext], GyomuError]: A result containing a tuple of
            a boolean indicating existence and the model project context, or a
            GyomuError.
    """
    model_search_result = (
        parameter_context.workspace_context.find_file_analysis_context(
            target_identity=resolved_type.symbol.identity
        )
    )
    if isinstance(model_search_result, Failure):
        return model_search_result.alt(
            lambda error: wrap_gyomu_error(message="fail to search model", error=error)
        )
    model_search = model_search_result.unwrap()
    if model_search is None:
        return Failure(
            GyomuError(
                "model not found",
                details={"identity": resolved_type.symbol.identity},
                operation="search model project",
                domain="test",
                reason="invalid_input",
            )
        )
    _, model_project_context = model_search
    symbol_context: SymbolDefaultConfigContext = SymbolDefaultConfigContext(
        type_default=resolved_type,
        workspace_context=parameter_context.workspace_context,
        project_context=model_project_context,
    )
    load_result = load_project_symbol_parameter_default_config(
        context=symbol_context, config_manager=parameter_context.config_manager
    )
    if isinstance(load_result, Failure):
        return load_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to load type parameter"
            )
        )
    return Success((load_result.unwrap() is not None, model_project_context))
