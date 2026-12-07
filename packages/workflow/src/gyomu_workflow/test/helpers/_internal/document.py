from pathlib import Path

from gyomu_python_analysis.resolve.models import PackageType, ReferencedType, SymbolType
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.error.validation import ValidationError
from gyomu_schema.protocols.interaction import InteractionExecutor
from gyomu_schema.schemas.config.test.model_defaults import (
    Parameter,
)
from gyomu_schema.schemas.interaction.request import (
    InputMode,
    InteractionDocumentRequest,
    InteractionRequest,
)
from gyomu_schema.schemas.interaction.result import (
    InteractionCancelled,
)
from gyomu_schema.schemas.python.type.structure import NameStructureAnalysis
from gyomu_schema.schemas.python.types import DeclarationIdentity
from gyomu_test.helper.defaults.referenced_types import aggregate_referenced_types
from gyomu_test.helper.defaults.requirements import (
    ResolvedParameterDefault,
)
from gyomu_test.helper.defaults.validate import (
    prepare_directory,
    validate_file_parameter,
)
from returns.result import Failure, Result, Success

from gyomu_workflow.test.helpers._internal.error import wrap_gyomu_error
from gyomu_workflow.test.helpers._internal.models import (
    DefaultTypeParameterContext,
)
from gyomu_workflow.test.helpers._internal.type_parameter_config import (
    save_package_type_parameter_default_in_workspace,
    save_symbol_type_parameter_default_in_model_project,
)


def _build_necessary_import_lines(
    context: DefaultTypeParameterContext,
) -> tuple[str, ...]:
    """Builds necessary import lines for missing types in the parameter context.

    Returns:
        tuple[str, ...]: Tuple of necessary import lines for missing types.
    """
    imports: list[str] = []
    for resolved_type in context.parameter.missing_types:
        if isinstance(resolved_type, SymbolType):
            imports.append(
                f"from {resolved_type.symbol.identity.get_module_name()} "
                f"import {resolved_type.symbol.identity.get_symbol_name()}"
            )
        elif isinstance(resolved_type, PackageType):
            identity = DeclarationIdentity.create_from_symbol_id(
                symbol_id=resolved_type.symbol_id
            )
            imports.append(
                f"from {identity.get_module_name()} import {identity.get_symbol_name()}"
            )
    return tuple(imports)


def _build_variable_line(context: DefaultTypeParameterContext) -> str:
    """Builds a variable definition line for the parameter.

    Returns:
        str: Formatted variable definition line.
    """
    return (
        f"{context.parameter.parameter.name}: "
        f"{context.parameter.parameter.parameter_type.text} = "
    )


class ComplexValueProvider:
    """Provider for complex parameter values via document editing.

    Provider for complex parameter values using document-based interaction.
    """

    def create_initial_text(
        self,
        context: DefaultTypeParameterContext,
    ) -> Result[str, GyomuError]:
        """Creates the initial text content for the document.

        Returns:
            Result[str, GyomuError]: Result containing the initial text or a GyomuError.
        """
        lines: list[str] = []
        lines.extend(_build_necessary_import_lines(context=context))
        lines.append(_build_variable_line(context=context))
        return Success("\n".join(lines))

    def parse(
        self,
        document: Path,
        context: DefaultTypeParameterContext,
    ) -> Result[Parameter, ValidationError]:
        """Parses the edited document to produce a parameter value.

        Returns:
            Result[Parameter, ValidationError]: Result containing the parsed Parameter
                or a ValidationError.
        """

        return validate_file_parameter(
            file_path=document,
            project_context=context.project_context,
            workspace_context=context.workspace_context,
            parameter_name=context.parameter.parameter.name,
        ).alt(
            lambda error: ValidationError(
                message="fail to compute parameter", location=(str(document),)
            ).chain(error)
        )


def _build_document_interaction_request(
    parameter_context: DefaultTypeParameterContext,
) -> Result[
    InteractionRequest[str, Path, DefaultTypeParameterContext, Parameter], GyomuError
]:
    """Builds an interaction request for document-based parameter definition.

    Returns:
        Result[InteractionRequest[str, Path, DefaultTypeParameterContext, Parameter],
            GyomuError]: Result containing the interaction request or a GyomuError.
    """

    complex_provider = ComplexValueProvider()
    prepare_result = prepare_directory(
        project_context=parameter_context.project_context
    )
    if isinstance(prepare_result, Failure):
        return prepare_result.alt(
            lambda error: wrap_gyomu_error(
                error, "fail to prepare validation directory"
            )
        )
    temporary_directory = prepare_result.unwrap()
    return Success(
        InteractionDocumentRequest[Path, DefaultTypeParameterContext, Parameter](
            instruction="Please define your type parameter for ",
            context=parameter_context,
            input_mode=InputMode.DOCUMENT,
            codec=complex_provider,
            text_provider=complex_provider,
            temporary_directory=temporary_directory,
            temporary_file_extension="py",
        )
    )


def define_document_parameter(
    parameter_context: DefaultTypeParameterContext,
    interaction: InteractionExecutor[str, Path],
) -> Result[ResolvedParameterDefault, GyomuError]:
    """Defines a parameter value using a document interaction.

    Returns:
        Result[ResolvedParameterDefault, GyomuError]: Result containing the resolved
            parameter default or a GyomuError.
    """
    request_result = _build_document_interaction_request(
        parameter_context=parameter_context
    )
    if isinstance(request_result, Failure):
        return request_result
    request = request_result.unwrap()
    interaction_result = interaction.execute(request=request)
    if isinstance(interaction_result, Failure):
        return interaction_result
    result = interaction_result.unwrap()
    if isinstance(result, InteractionCancelled):
        return Failure(
            GyomuError(
                "parameter was not defined by user",
                operation="test",
                domain="test",
                reason="external_failure",
            )
        )

    referenced_types: list[ReferencedType] = []
    for missing in parameter_context.parameter.missing_types:
        if isinstance(missing, SymbolType | PackageType):
            referenced_types.append(missing)

    aggregate_result = aggregate_referenced_types(
        parameter=result.value,
        referenced_types=referenced_types,
        workspace_context=parameter_context.workspace_context,
    )
    if isinstance(aggregate_result, Failure):
        return aggregate_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to aggregate referenced type"
            )
        )

    # aggregate_types = aggregate_result.unwrap()

    if parameter_context.parameter.parameter.parameter_type.structure is not None:
        structure = parameter_context.parameter.parameter.parameter_type.structure
        if (
            isinstance(structure, NameStructureAnalysis)
            and len(parameter_context.parameter.missing_types) == 1
        ):
            target_type = parameter_context.parameter.missing_types[0]

            if isinstance(target_type, SymbolType):
                save_result = save_symbol_type_parameter_default_in_model_project(
                    parameter_context=parameter_context,
                    parameter=result.value,
                    resolved_type=target_type,
                )
                if isinstance(save_result, Failure):
                    return save_result
            elif isinstance(target_type, PackageType):
                save_result = save_package_type_parameter_default_in_workspace(
                    parameter_context=parameter_context,
                    parameter=result.value,
                    resolved_type=target_type,
                )
                if isinstance(save_result, Failure):
                    return save_result
    return Success(
        ResolvedParameterDefault(
            parameter=parameter_context.parameter.parameter,
            default=result.value,
            referenced_types=tuple(referenced_types),
        )
    )
