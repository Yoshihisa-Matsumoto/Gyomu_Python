from gyomu_infra.filesystem.file_io import (
    copy_file,
    create_temp_file,
    ensure_directory,
)
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_schema.schemas.types import FullPath
from returns.result import Failure, Result, Success

from gyomu_workflow.test.helpers._internal.error import wrap_gyomu_error


def prepare_helper_file_for_update(
    helper_file_full_path: FullPath,
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
) -> Result[ProjectRelativePath, GyomuError]:
    """Prepare a temporary helper file for update.

    Prepares a temporary helper file copy for update testing.

    Args:
        helper_file_full_path (FullPath): Full path to the helper file to be prepared.
        project_context (ProjectContext): Project context containing root path
            information.
        workspace_context (WorkspaceContext): Workspace context containing root project
            references.

    Returns:
        Result[ProjectRelativePath, GyomuError]: A Result containing the project
            relative path to the prepared temporary file on success, or a GyomuError on
            failure.
    """

    temp_dir = project_context.project_root / "test_support" / "validation_workspace"
    dir_result = ensure_directory(temp_dir)
    if isinstance(dir_result, Failure):
        return dir_result.alt(
            lambda error: wrap_gyomu_error(
                message="fail to prepare temp foloder", error=error
            )
        )
    temp_file_result = create_temp_file(temporary_directory=temp_dir, extension="py")
    if isinstance(temp_file_result, Failure):
        return temp_file_result.alt(
            lambda error: wrap_gyomu_error(
                error=error, message="fail to create temp file"
            )
        )
    temp_file_full_path = temp_file_result.unwrap()
    temp_file_project_relative_path = ProjectRelativePath(
        temp_file_full_path.relative_to(
            workspace_context.root_project_context.project_root
        )
    )
    if helper_file_full_path.exists():
        copy_result = copy_file(
            source_file=helper_file_full_path,
            destination_file=temp_file_full_path,
        )
        if isinstance(copy_result, Failure):
            return copy_result.alt(
                lambda error: wrap_gyomu_error(
                    error=error,
                    message="fail to copy helper file",
                )
            )

    return Success(temp_file_project_relative_path)
