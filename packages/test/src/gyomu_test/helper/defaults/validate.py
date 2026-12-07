from pathlib import Path

from gyomu_infra.filesystem.file_io import ensure_directory, write_text
from gyomu_python_analysis.analysis.load_file_context import load_file_analysis_context
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.tools.mypy.check import check_file
from gyomu_schema.schemas.config.test.model_defaults import Parameter
from gyomu_schema.schemas.python.types import ProjectRelativePath, WorkspaceRelativePath
from gyomu_schema.schemas.python.variable import VariableAnalysis
from returns.result import Failure, Result, Success

from gyomu_test.error.test import GyomuTestError
from gyomu_test.helper.inventory.parameter.expression import (
    build_parameter_from_expression,
)


def prepare_directory(project_context: ProjectContext) -> Result[Path, GyomuTestError]:
    """Prepares the validation workspace directory for the test project.

    Args:
        project_context (ProjectContext): Project context containing the project root
            path.

    Returns:
        Result[Path, GyomuTestError]: A Result containing the Path to the prepared
            directory on success, or a GyomuTestError on failure.
    """
    full_path = project_context.project_root / "test_support" / "validation_workspace"
    result = ensure_directory(full_path)
    if isinstance(result, Failure):
        return result.alt(
            lambda error: GyomuTestError(
                "fail to create validation_workspace folder"
            ).chain(error)
        )
    init_path = full_path / "__init__.py"
    if not init_path.exists():
        write_result = write_text(path=init_path, content="")
        if isinstance(write_result, Failure):
            return write_result.alt(
                lambda error: GyomuTestError("fail to create __init__.py").chain(error)
            )
    return Success(full_path)


def validate_file_parameter(
    file_path: Path,
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
    parameter_name: str,
) -> Result[Parameter, GyomuTestError]:
    """Validates a file parameter by running type checks and analyzing its content.

    Args:
        file_path (Path): Path to the file to validate.
        project_context (ProjectContext): Project context containing project
            configuration.
        workspace_context (WorkspaceContext): Workspace context for resolving relative
            paths.
        parameter_name (str): Expected name of the parameter symbol.

    Returns:
        Result[Parameter, GyomuTestError]: A Result containing the parsed Parameter on
            success, or a GyomuTestError on failure.
    """
    prepare_result = prepare_directory(project_context)
    if isinstance(prepare_result, Failure):
        return prepare_result

    check_result = check_file(
        workspace_relative_file_path=WorkspaceRelativePath(
            file_path.relative_to(workspace_context.root_project_context.project_root)
        ),
        target_project_context=project_context,
        workspace_context=workspace_context,
    )
    if isinstance(check_result, Failure):
        return check_result.alt(lambda error: GyomuTestError("mypy error").chain(error))
    mypy_result = check_result.unwrap()
    if not mypy_result.success:
        return Failure(
            GyomuTestError(
                "Mypy Type Error",
                details={
                    "diagnostics": mypy_result.diagnostics,
                    "details": mypy_result.details,
                },
            )
        )

    project_relative_path = file_path.relative_to(
        workspace_context.root_project_context.project_root
    )

    file_result = load_file_analysis_context(
        context=workspace_context.root_project_context,
        file_path=ProjectRelativePath(project_relative_path),
    )
    if isinstance(file_result, Failure):
        return file_result.alt(
            lambda error: GyomuTestError("fail to load temp file").chain(error)
        )

    file_context = file_result.unwrap()
    if len(file_context.analysis.symbols) != 1:
        if not file_context.analysis.symbols:
            return Failure(GyomuTestError("invalid python file. no symbol to analyze"))
        else:
            return Failure(
                GyomuTestError("invalid python file. multiple symbols inside it")
            )
    target_symbol = file_context.analysis.symbols[0]
    if not isinstance(target_symbol, VariableAnalysis):
        return Failure(GyomuTestError("Invalid symbol type. Must be variable"))
    if target_symbol.name != parameter_name:
        return Failure(
            GyomuTestError(f"Symbol name is invalid, must be {parameter_name}")
        )

    if target_symbol.value_expression is None:
        return Failure(GyomuTestError("symbol has no valid value"))
    parameter = build_parameter_from_expression(
        expression=target_symbol.value_expression, module=file_context.analysis
    )
    return Success(parameter)
