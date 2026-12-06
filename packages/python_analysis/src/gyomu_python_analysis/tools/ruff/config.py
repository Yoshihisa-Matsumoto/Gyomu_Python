from gyomu_schema.schemas.python.types import WorkspaceRelativePath

from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_python_analysis.tools.ruff.models import RuffCheckConfig


def for_file(
    workspace_relative_file_path: WorkspaceRelativePath,
    workspace_context: WorkspaceContext,
) -> RuffCheckConfig:
    """Create RuffCheckConfig for a specific file.

    Constructs and returns a RuffCheckConfig for checking a specific file within the
    workspace.

    Args:
        workspace_relative_file_path (WorkspaceRelativePath): Workspace-relative path of
            the target file.
        workspace_context (WorkspaceContext): Workspace context containing root project
            and path information.

    Returns:
        RuffCheckConfig: Configuration for checking the specified file.
    """

    return RuffCheckConfig(
        target=(
            workspace_context.root_project_context.project_root
            / workspace_relative_file_path
        ),
        working_directory=workspace_context.root_project_context.project_root,
    )


def for_project(
    target_project_context: ProjectContext,
    workspace_context: WorkspaceContext,
) -> RuffCheckConfig:
    """Create RuffCheckConfig for a target project.

    Constructs and returns a RuffCheckConfig for checking a target project within the
    workspace.

    Args:
        target_project_context (ProjectContext): Target project context to be checked.
        workspace_context (WorkspaceContext): Workspace context containing root project
            information.

    Returns:
        RuffCheckConfig: Configuration for checking the target project.
    """

    return RuffCheckConfig(
        target=target_project_context.project_root,
        working_directory=workspace_context.root_project_context.project_root,
    )


def for_workspace(
    workspace_context: WorkspaceContext,
) -> RuffCheckConfig:
    """Create RuffCheckConfig for the workspace.

    Constructs and returns a RuffCheckConfig for checking the entire workspace.

    Args:
        workspace_context (WorkspaceContext): Workspace context containing workspace
            root paths.

    Returns:
        RuffCheckConfig: Configuration for checking the entire workspace.
    """
    workspace_root = workspace_context.workspace_root

    return RuffCheckConfig(
        target=workspace_root.path,
        working_directory=workspace_root.path,
    )
