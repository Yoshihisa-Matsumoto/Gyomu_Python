from gyomu_schema.schemas.python.types import ProjectRelativePath, WorkspaceRelativePath

from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext


def project_relative_path_to_workspace_relative_path(
    path: ProjectRelativePath,
    project_context: ProjectContext,
    workspace_context: WorkspaceContext,
) -> WorkspaceRelativePath:
    """Convert a project-relative path to a workspace-relative path."""
    project_full_path = project_context.project_root / path

    return WorkspaceRelativePath(
        project_full_path.relative_to(workspace_context.workspace_root.path)
    )
