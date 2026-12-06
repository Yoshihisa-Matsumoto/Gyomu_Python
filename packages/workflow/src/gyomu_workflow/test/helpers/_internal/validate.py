from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.tools.mypy.check import check_project_target
from gyomu_python_analysis.tools.mypy.models import MypyTarget
from gyomu_python_analysis.tools.ruff.check import (
    check_file_lint,
)
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.schemas.python.types import WorkspaceRelativePath
from gyomu_test.helper.inventory.config import (
    get_helper_file_paths,
)
from returns.result import Failure, Result, Success

from gyomu_workflow.test.helpers._internal.error import wrap_gyomu_error


def validate_helper_files(
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
) -> Result[None, GyomuError]:
    """Validates helper files using mypy and ruff linting.

    Args:
        workspace_context (WorkspaceContext): Workspace context for analysis
        project_context (ProjectContext): Project context for the target project

    Returns:
        Result[None, GyomuError]: A Result indicating success with None or a GyomuError
            on failure.
    """

    # run mypy validation
    check_mypy_result = check_project_target(
        target=MypyTarget.TEST_SUPPORT,
        target_project_context=project_context,
        workspace_context=workspace_context,
    )
    if isinstance(check_mypy_result, Failure):
        return check_mypy_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="mypy check fail on file"
            )
        )
    mypy_result = check_mypy_result.unwrap()
    if not mypy_result.success:
        return Failure(
            GyomuError(
                message="mypy validation error",
                operation="inventory",
                domain="test",
                reason="external_failure",
                details={"validation": mypy_result.diagnostics},
            )
        )

    helper_file_path_result = get_helper_file_paths(
        project_context=project_context, existing_only=True
    )
    if isinstance(helper_file_path_result, Failure):
        return helper_file_path_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to enumerate helper file path list"
            )
        )
    for helper_file_path in helper_file_path_result.unwrap():
        helper_file_workspace_relative_path = WorkspaceRelativePath(
            (project_context.project_root / helper_file_path).relative_to(
                workspace_context.workspace_root.path
            )
        )
        check_ruff_lint_result = check_file_lint(
            workspace_relative_file_path=helper_file_workspace_relative_path,
            workspace_context=workspace_context,
        )
        if isinstance(check_ruff_lint_result, Failure):
            return check_ruff_lint_result.alt(
                lambda error: wrap_gyomu_error(
                    error=error, message="ruff format lint fail on file"
                )
            )
        ruff_result = check_ruff_lint_result.unwrap()
        if not ruff_result.success:
            return Failure(
                GyomuError(
                    message="ruff lint validation error",
                    operation="inventory",
                    domain="test",
                    reason="external_failure",
                    details={"validation": ruff_result.diagnostics},
                )
            )
    return Success(None)
