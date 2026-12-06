from collections.abc import Mapping
from pathlib import Path

from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.resolve.models import (
    LiteralValueType,
    PrimitiveType,
    ReferencedType,
    ResolvedType,
    SymbolType,
)
from gyomu_schema.schemas.config.test.model_defaults import (
    ModelDefault,
    Parameter,
    PrimitiveDefault,
)
from gyomu_schema.schemas.python.function_analysis import FunctionAnalysis
from gyomu_schema.schemas.python.types import (
    DeclarationIdentity,
    ProjectRelativePath,
    PythonPath,
)
from gyomu_schema.schemas.testing.helper import ParameterInfo, TargetClassKind
from gyomu_schema.schemas.types import FullPath
from gyomu_test.error.inventory import (
    DuplicateHelper,
    FileInventoryError,
    FunctionInformation,
    InvalidReference,
    MissingTypeAnnotation,
    ProjectInventoryError,
)
from gyomu_test.error.parameter import (
    MissingFunctionParameterDefault,
    MissingTypeParameterDefaultError,
    ParameterDefaultResolutionError,
)
from gyomu_test.error.test import GyomuTestError
from gyomu_test.helper.defaults.requirements import (
    ConfiguredParameterDefault,
    MissingParameterDefault,
    ResolvedHelperSymbolDefault,
    ResolvedNonHelperDefault,
    ResolvedParameter,
    ResolvedParameterDefault,
    ResolvedPrimitiveDefault,
)
from gyomu_test.helper.inventory.config import DefaultConfigPathContext
from gyomu_test.helper.inventory.existing import HelperFunctionCandidate

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    create_primitive_type,
    create_symbol_type,
)
from packages.schema.test_support.config_helpers import (
    create_literal_parameter,
    create_model_default,
    create_none_parameter,
    create_primitive_default,
)
from packages.schema.test_support.python_helpers import (
    create_declaration_identity,
    create_function_analysis,
)
from packages.schema.test_support.testing_helpers import create_parameter_info

MONOREPO_FIXTURES_ROOT = FullPath(Path(__file__).parent / "monorepo_fixtures")


def create_test_error(
    message: str = "Test", details: Mapping[str, object] | None = None
) -> GyomuTestError:
    return GyomuTestError(message=message, details=details)


def create_resolved_helper_symbol_default(
    resolved_type: SymbolType = create_symbol_type(),
    model_kind: TargetClassKind = TargetClassKind.DATACLASS,
) -> ResolvedHelperSymbolDefault:
    return ResolvedHelperSymbolDefault(
        resolved_type=resolved_type,
        model_kind=model_kind,
    )


def create_resolved_non_helper_default(
    resolved_type: SymbolType = create_symbol_type(),
    config: ModelDefault = create_model_default(),
) -> ResolvedNonHelperDefault:
    return ResolvedNonHelperDefault(
        resolved_type=resolved_type,
        config=config,
    )


def create_resolved_primitive_default(
    resolved_type: PrimitiveType | LiteralValueType = create_primitive_type(),
    config: PrimitiveDefault = create_primitive_default(),
) -> ResolvedPrimitiveDefault:
    return ResolvedPrimitiveDefault(
        resolved_type=resolved_type,
        config=config,
    )


def create_missing_parameter_default(
    parameter: ParameterInfo = create_parameter_info(),
    missing_types: tuple[ResolvedType, ...] = (create_primitive_type(),),
) -> MissingParameterDefault:
    return MissingParameterDefault(
        parameter=parameter,
        missing_types=missing_types,
    )


def create_resolved_parameter_default(
    parameter: ParameterInfo = create_parameter_info(),
    default: Parameter = create_literal_parameter(),
    referenced_types: tuple[ReferencedType, ...] = (),
) -> ResolvedParameterDefault:
    return ResolvedParameterDefault(
        parameter=parameter,
        default=default,
        referenced_types=referenced_types,
    )


def create_configured_parameter_default(
    parameter: ParameterInfo = create_parameter_info(),
) -> ConfiguredParameterDefault:
    return ConfiguredParameterDefault(
        parameter=parameter,
    )


def create_resolved_parameter(
    parameter: Parameter = create_none_parameter(),
    referenced_types: list[ReferencedType] = [],
) -> ResolvedParameter:
    return ResolvedParameter(
        parameter=parameter,
        referenced_types=referenced_types,
    )


def create_gyomu_test_error(
    message: str = "test",
    details: Mapping[str, object] | None = None,
) -> GyomuTestError:
    return GyomuTestError(
        message=message,
        details=details,
    )


def create_helper_function_candidate(
    function: FunctionAnalysis = create_function_analysis(),
    target_identity: DeclarationIdentity = create_declaration_identity(),
) -> HelperFunctionCandidate:
    return HelperFunctionCandidate(
        function=function,
        target_identity=target_identity,
    )


def create_missing_function_parameter_default(
    identity: DeclarationIdentity = create_declaration_identity(),
    parameter: ParameterInfo = create_parameter_info(),
) -> MissingFunctionParameterDefault:
    return MissingFunctionParameterDefault(
        identity=identity,
        parameter=parameter,
    )


def create_missing_type_parameter_default_error(
    symbol_name: str = "test",
) -> MissingTypeParameterDefaultError:
    return MissingTypeParameterDefaultError(
        symbol_name=symbol_name,
    )


def create_parameter_default_resolution_error(
    message: str = "test",
    target_identity: DeclarationIdentity = create_declaration_identity(),
    function_parameters: tuple[MissingFunctionParameterDefault, ...] = (),
    type_parameters: tuple[MissingTypeParameterDefaultError, ...] = (),
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> ParameterDefaultResolutionError:
    return ParameterDefaultResolutionError(
        message=message,
        target_identity=target_identity,
        function_parameters=function_parameters,
        type_parameters=type_parameters,
        context=context,
        details=details,
    )


def create_default_config_path_context(
    python_path: PythonPath = PythonPath("test::Test"),
    project_context: ProjectContext = build_project_context(),
) -> DefaultConfigPathContext:
    return DefaultConfigPathContext(
        python_path=python_path,
        project_context=project_context,
    )


def create_function_information(
    function_name: str = "test",
    file_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
) -> FunctionInformation:
    return FunctionInformation(
        function_name=function_name,
        file_path=file_path,
    )


def create_duplicate_helper(
    target_identity: DeclarationIdentity = create_declaration_identity(),
    functions: tuple[FunctionInformation, ...] = (),
) -> DuplicateHelper:
    return DuplicateHelper(
        target_identity=target_identity,
        functions=functions,
    )


def create_missing_type_annotation(
    identity: DeclarationIdentity = create_declaration_identity(),
) -> MissingTypeAnnotation:
    return MissingTypeAnnotation(
        identity=identity,
    )


def create_invalid_reference(
    identity: DeclarationIdentity = create_declaration_identity(),
    reference: str = "test",
) -> InvalidReference:
    return InvalidReference(
        identity=identity,
        reference=reference,
    )


def create_file_inventory_error(
    project_relative_path: ProjectRelativePath = ProjectRelativePath(Path("src")),
    missing_annotations: tuple[MissingTypeAnnotation, ...] = (),
    reference_errors: tuple[InvalidReference, ...] = (),
) -> FileInventoryError:
    return FileInventoryError(
        project_relative_path=project_relative_path,
        missing_annotations=missing_annotations,
        reference_errors=reference_errors,
    )


def create_project_inventory_error(
    message: str = "test",
    project_name: str = "test",
    project_root: FullPath = FullPath(Path("src")),
    error_files: tuple[FileInventoryError, ...] = (),
    duplicates: tuple[DuplicateHelper, ...] = (),
    context: str | None = None,
    details: Mapping[str, object] | None = None,
) -> ProjectInventoryError:
    return ProjectInventoryError(
        message=message,
        project_name=project_name,
        project_root=project_root,
        error_files=error_files,
        duplicates=duplicates,
        context=context,
        details=details,
    )
