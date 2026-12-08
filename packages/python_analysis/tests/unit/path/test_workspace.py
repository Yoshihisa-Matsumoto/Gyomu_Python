from pathlib import Path

from gyomu_python_analysis.path.workspace import (
    project_relative_path_to_workspace_relative_path,
)
from gyomu_schema.schemas.python.types import ProjectRelativePath, WorkspaceRelativePath
from gyomu_schema.schemas.types import FullPath

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_workspace_root,
)


class TestProjectRelativePathToWorkspaceRelativePath:
    def test_simple(self) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project"))
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        result = project_relative_path_to_workspace_relative_path(
            path=ProjectRelativePath(Path("src/simple/user.py")),
            project_context=project_context,
            workspace_context=workspace_context,
        )
        assert result == WorkspaceRelativePath(
            Path("packages/project/src/simple/user.py")
        )
