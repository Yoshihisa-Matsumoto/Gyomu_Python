from pathlib import Path
from unittest.mock import Mock

from gyomu_schema.schemas.types import FullPath
from gyomu_workflow.test.helpers.update import (
    prepare_helper_file_for_update,
)
from pytest import MonkeyPatch
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import (
    create_project_context,
    create_workspace_context,
    create_workspace_root,
)
from packages.schema.test_support.helpers import (
    create_gyomu_error,
)


class TestPrepareHelperFileForUpdate:
    def test_copies_existing_helper_file(
        self,
        tmp_path: Path,
    ) -> None:
        # Arrange
        project_root = FullPath(tmp_path / "project")
        project_root.mkdir()
        helper_file_path = project_root / "test_support" / "helpers.py"
        helper_file_path.parent.mkdir()
        original_content = "def create_example() -> int:\n    return 1\n"
        helper_file_path.write_text(original_content, encoding="utf-8")

        project_context = create_project_context(project_root)
        workspace_context = create_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(tmp_path)),
        )

        # Act
        result = prepare_helper_file_for_update(
            helper_file_full_path=FullPath(helper_file_path),
            project_context=project_context,
            workspace_context=workspace_context,
        )

        # Assert
        assert isinstance(result, Success)
        temp_file_path = workspace_context.workspace_root.path / result.unwrap()
        assert temp_file_path != helper_file_path
        assert temp_file_path.exists()
        assert temp_file_path.read_text(encoding="utf-8") == original_content
        assert helper_file_path.read_text(encoding="utf-8") == original_content

    def test_creates_empty_temp_file_when_helper_file_does_not_exist(
        self,
        tmp_path: Path,
    ) -> None:
        # Arrange
        project_root = FullPath(tmp_path / "project")
        project_root.mkdir()
        helper_file_path = project_root / "test_support" / "helpers.py"

        project_context = create_project_context(project_root)
        workspace_context = create_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(tmp_path)),
        )

        # Act
        result = prepare_helper_file_for_update(
            helper_file_full_path=FullPath(helper_file_path),
            project_context=project_context,
            workspace_context=workspace_context,
        )

        # Assert
        assert isinstance(result, Success)
        temp_file_path = workspace_context.workspace_root.path / result.unwrap()
        assert temp_file_path != helper_file_path
        assert temp_file_path.exists()
        assert temp_file_path.read_text(encoding="utf-8") == ""
        assert not helper_file_path.exists()

    def test_returns_failure_when_ensuring_temp_directory_fails(
        self,
        tmp_path: Path,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        project_root = FullPath(tmp_path / "project")
        project_root.mkdir()
        helper_file_path = project_root / "test_support" / "helpers.py"

        project_context = create_project_context(project_root)
        workspace_context = create_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(tmp_path)),
        )
        error = create_gyomu_error()

        ensure_directory_mock = Mock(return_value=Failure(error))
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.prepare.ensure_directory",
            ensure_directory_mock,
        )

        # Act
        result = prepare_helper_file_for_update(
            helper_file_full_path=FullPath(helper_file_path),
            project_context=project_context,
            workspace_context=workspace_context,
        )

        # Assert
        assert isinstance(result, Failure)
        assert result.failure().message == "fail to prepare temp foloder"
        ensure_directory_mock.assert_called_once_with(
            project_root / "test_support" / "validation_workspace"
        )

    def test_returns_failure_when_creating_temp_file_fails(
        self,
        tmp_path: Path,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        project_root = FullPath(tmp_path / "project")
        project_root.mkdir()

        helper_file_path = project_root / "test_support" / "helpers.py"

        project_context = create_project_context(project_root)
        workspace_context = create_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(tmp_path)),
        )
        error = create_gyomu_error()

        create_temp_file_mock = Mock(return_value=Failure(error))
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.prepare.create_temp_file",
            create_temp_file_mock,
        )

        # Act
        result = prepare_helper_file_for_update(
            helper_file_full_path=FullPath(helper_file_path),
            project_context=project_context,
            workspace_context=workspace_context,
        )

        # Assert
        assert isinstance(result, Failure)
        assert result.failure().message == "fail to create temp file"
        create_temp_file_mock.assert_called_once_with(
            temporary_directory=project_root / "test_support" / "validation_workspace",
            extension="py",
        )

    def test_returns_failure_when_copying_helper_file_fails(
        self,
        tmp_path: Path,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        project_root = FullPath(tmp_path / "project")
        project_root.mkdir()

        helper_file_path = project_root / "test_support" / "helpers.py"
        helper_file_path.parent.mkdir()
        helper_file_path.write_text(
            "def create_example() -> int:\n    return 1\n",
            encoding="utf-8",
        )

        project_context = create_project_context(project_root)
        workspace_context = create_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(tmp_path)),
        )
        error = create_gyomu_error()

        copy_file_mock = Mock(return_value=Failure(error))
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.prepare.copy_file",
            copy_file_mock,
        )

        # Act
        result = prepare_helper_file_for_update(
            helper_file_full_path=FullPath(helper_file_path),
            project_context=project_context,
            workspace_context=workspace_context,
        )

        # Assert
        assert isinstance(result, Failure)
        assert result.failure().message == "fail to copy helper file"
        copy_file_mock.assert_called_once_with(
            source_file=helper_file_path,
            destination_file=copy_file_mock.call_args.kwargs["destination_file"],
        )
        assert helper_file_path.read_text(encoding="utf-8") == (
            "def create_example() -> int:\n    return 1\n"
        )
