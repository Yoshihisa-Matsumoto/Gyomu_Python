from gyomu_python_analysis.analysis.initialize import (
    initialize_project_from_workspace,
)
from gyomu_python_analysis.project.context import WorkspaceProject
from gyomu_python_analysis.project.workspace import WorkspaceContext
from gyomu_test.helper.inventory.migration import migrate


def migrate_default_from_existing_helpers(
    workspace_context: WorkspaceContext,
    workspace_project_context: WorkspaceProject,
    # additional_filename: str | None = None,
) -> None:
    """Migrates default settings from existing helper files within the workspace.

    Args:
        workspace_context (WorkspaceContext): The workspace context.
        workspace_project_context (WorkspaceProject): The workspace project context.

    Returns:
        None: None
    """
    project_context = initialize_project_from_workspace(
        workspace_path=workspace_context.workspace_root.path,
        project=workspace_project_context,
    )
    migrate(
        workspace_context=workspace_context,
        project_context=project_context,
        # helper_files=(ProjectRelativePath(Path("test_support/helpers.py")),)
        # if additional_filename is None
        # else (
        #     ProjectRelativePath(Path("test_support/helpers.py")),
        #     ProjectRelativePath(Path(f"test_support/{additional_filename}.py")),
        # ),
    )
