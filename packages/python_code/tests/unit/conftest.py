from pathlib import Path

import pytest
from gyomu_python_analysis.analysis.workspace import initialize_workspace_context
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_python_analysis.project.workspace import (
    WorkspaceContext,
    WorkspaceRoot,
    WorkspaceRootKind,
)
from gyomu_schema.schemas.types import FullPath

FIXTURES_ROOT = FullPath(
    Path(__file__).parent.parent.parent / "test_support" / "fixtures"
)


@pytest.fixture
def fixture_workspace() -> WorkspaceContext:
    return initialize_workspace_context(
        WorkspaceRoot(path=FIXTURES_ROOT, kind=WorkspaceRootKind.STANDALONE_PROJECT)
    ).unwrap()


@pytest.fixture
def fixture_project(fixture_workspace: WorkspaceContext) -> ProjectContext:
    project_context = fixture_workspace.get_project_context("test-fixture")
    assert project_context
    return project_context
