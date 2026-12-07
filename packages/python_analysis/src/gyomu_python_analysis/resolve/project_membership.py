from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from returns.result import Failure, Result, Success

from gyomu_python_analysis.analysis.initialize import (
    find_package_roots_from_workspace_project,
)
from gyomu_python_analysis.error.resolve import ResolveError
from gyomu_python_analysis.project.context import (
    PackageRoot,
    ProjectContext,
    WorkspaceProject,
)
from gyomu_python_analysis.project.workspace import WorkspaceContext


def is_file_in_project(
    file_context: FileAnalysisContext,
    project_context: ProjectContext,
) -> bool:
    """Determine if a file is part of the project based on its package roots.

    Args:
        file_context (FileAnalysisContext): The file analysis context.
        project_context (ProjectContext): The project context.

    Returns:
        bool: True if the file is within the project roots, False otherwise.
    """
    return _is_file_in_project_roots(
        file_context=file_context, package_roots=project_context.package_roots
    )


def find_workspace_project(
    file_context: FileAnalysisContext,
    workspace_context: WorkspaceContext,
) -> Result[WorkspaceProject, ResolveError]:
    """Find the workspace project that contains the given file.

    Args:
        file_context (FileAnalysisContext): The file analysis context.
        workspace_context (WorkspaceContext): The workspace context.

    Returns:
        Result[WorkspaceProject, ResolveError]: A Result containing the matching
            WorkspaceProject on success, or a ResolveError on failure.
    """
    for workspace_project in workspace_context.projects:
        if _is_file_in_workspace_project(
            file_context=file_context,
            workspace_context=workspace_context,
            workspace_project=workspace_project,
        ):
            return Success(workspace_project)

    return Failure(
        ResolveError(
            message=(
                "Could not find the workspace project containing "
                f"module '{file_context.analysis.module_name}'."
            ),
            reference=file_context.analysis.module_name,
        )
    )


def _is_file_in_project_roots(
    file_context: FileAnalysisContext, package_roots: tuple[PackageRoot, ...]
) -> bool:
    """Checks if a file falls within any of the given package roots.

    Returns:
        bool: True if the file belongs to any of the package roots, False otherwise.
    """
    module_name = file_context.analysis.module_name

    return any(
        module_name == root.module_name
        or module_name.startswith(f"{root.module_name}.")
        for root in package_roots
    )


def _is_file_in_workspace_project(
    file_context: FileAnalysisContext,
    workspace_context: WorkspaceContext,
    workspace_project: WorkspaceProject,
) -> bool:
    """Determines whether a file belongs to a specific workspace project.

    Returns:
        bool: True if the file belongs to the workspace project, False otherwise.
    """
    package_roots = find_package_roots_from_workspace_project(
        workspace_path=workspace_context.workspace_root.path, project=workspace_project
    )
    return _is_file_in_project_roots(
        file_context=file_context, package_roots=package_roots
    )
