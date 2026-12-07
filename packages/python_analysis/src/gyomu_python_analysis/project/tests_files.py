from pathlib import Path

from gyomu_infra.filesystem.file_io import enumerate_files
from gyomu_schema.schemas.python.types import ProjectRelativePath, WorkspaceRelativePath

from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import WorkspaceContext

TEST_DEFAULT_PATH = ProjectRelativePath(Path("tests"))
"""Default project-relative path for test files."""


def enumerate_test_files(
    workspace_context: WorkspaceContext,
    project_context: ProjectContext,
    test_path: ProjectRelativePath = TEST_DEFAULT_PATH,
) -> frozenset[WorkspaceRelativePath]:
    """Enumerate Python test files within a project.

    Args:
        workspace_context (WorkspaceContext): Workspace context for the analysis
        project_context (ProjectContext): Project context for the analysis
        test_path (ProjectRelativePath): Project-relative path to search for test files

    Returns:
        frozenset[WorkspaceRelativePath]: Frozenset of workspace-relative paths to
            python test files
    """
    root_path = project_context.project_root / test_path
    files = enumerate_files(
        path=root_path,
        filter=_is_python_test_file,
        relative_to=workspace_context.workspace_root.path,
    )
    return frozenset(WorkspaceRelativePath(path) for path in files)


def _is_python_test_file(path: Path) -> bool:
    """Check if the given path is a Python file.

    Args:
        path (Path): Path to check

    Returns:
        bool: True if the path is a Python file, False otherwise
    """

    return path.suffix == ".py"
