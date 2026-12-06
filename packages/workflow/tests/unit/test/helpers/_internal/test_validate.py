from pathlib import Path
from unittest.mock import Mock, call

from gyomu_python_analysis.tools.mypy.models import MypyTarget
from gyomu_schema.schemas.python.types import (
    ProjectRelativePath,
    WorkspaceRelativePath,
)
from gyomu_workflow.test.helpers.update import (
    validate_helper_files,
)
from pytest import MonkeyPatch
from returns.result import Failure, Success

from packages.schema.test_support.helpers import (
    create_gyomu_error,
)


class TestValidateHelperFile:
    def test_returns_success_when_all_validation_pass(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))
        helper_file_path2 = ProjectRelativePath(Path("src/helpers2.py"))

        workspace_context = Mock()
        workspace_context.workspace_root.path = "/tmp"
        project_context = Mock()
        project_context.project_root = "/tmp"

        check_mypy = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        check_ruff_lint = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        get_helper_file_paths = Mock(
            return_value=Success((helper_file_path, helper_file_path2))
        )

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_project_target",
            check_mypy,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.get_helper_file_paths",
            get_helper_file_paths,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_file_lint",
            check_ruff_lint,
        )

        # Act
        result = validate_helper_files(
            workspace_context=workspace_context,
            project_context=project_context,
        )

        # Assert
        assert result == Success(None)

        check_mypy.assert_called_once_with(
            target=MypyTarget.TEST_SUPPORT,
            target_project_context=project_context,
            workspace_context=workspace_context,
        )
        get_helper_file_paths.assert_called_with(
            project_context=project_context, existing_only=True
        )
        check_ruff_lint.assert_has_calls(
            [
                call(
                    workspace_relative_file_path=WorkspaceRelativePath(
                        Path("src/helpers.py")
                    ),
                    workspace_context=workspace_context,
                ),
                call(
                    workspace_relative_file_path=WorkspaceRelativePath(
                        Path("src/helpers2.py")
                    ),
                    workspace_context=workspace_context,
                ),
            ]
        )
        assert check_ruff_lint.call_count == 2

    def test_returns_failure_when_mypy_check_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))

        workspace_context = Mock()
        workspace_context.workspace_root.path = "/tmp"
        project_context = Mock()
        project_context.project_root = "/tmp"

        check_mypy = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        check_ruff_lint = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        get_helper_file_paths = Mock(return_value=Success((helper_file_path,)))

        error = create_gyomu_error()
        check_mypy = Mock(return_value=Failure(error))
        check_ruff_lint = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_project_target",
            check_mypy,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.get_helper_file_paths",
            get_helper_file_paths,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_file_lint",
            check_ruff_lint,
        )

        # Act
        result = validate_helper_files(
            workspace_context=workspace_context,
            project_context=project_context,
        )

        # Assert
        assert isinstance(result, Failure)
        check_mypy.assert_called_once_with(
            target=MypyTarget.TEST_SUPPORT,
            target_project_context=project_context,
            workspace_context=workspace_context,
        )
        get_helper_file_paths.assert_not_called()
        check_ruff_lint.assert_not_called()

    def test_returns_failure_when_mypy_validation_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))

        workspace_context = Mock()
        workspace_context.workspace_root.path = "/tmp"
        project_context = Mock()
        project_context.project_root = "/tmp"

        check_mypy = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        check_ruff_lint = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        get_helper_file_paths = Mock(return_value=Success((helper_file_path,)))

        diagnostics = ("mypy validation error",)
        check_mypy = Mock(
            return_value=Success(Mock(success=False, diagnostics=diagnostics))
        )
        check_ruff_lint = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_project_target",
            check_mypy,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.get_helper_file_paths",
            get_helper_file_paths,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_file_lint",
            check_ruff_lint,
        )

        # Act
        result = validate_helper_files(
            workspace_context=workspace_context,
            project_context=project_context,
        )

        # Assert
        assert isinstance(result, Failure)
        check_mypy.assert_called_once()
        get_helper_file_paths.assert_not_called()
        check_ruff_lint.assert_not_called()

    def test_returns_failure_when_ruff_lint_check_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))

        workspace_context = Mock()
        workspace_context.workspace_root.path = "/tmp"
        project_context = Mock()
        project_context.project_root = "/tmp"

        check_mypy = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        get_helper_file_paths = Mock(return_value=Success((helper_file_path,)))

        error = create_gyomu_error()
        check_ruff_lint = Mock(return_value=Failure(error))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_project_target",
            check_mypy,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.get_helper_file_paths",
            get_helper_file_paths,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_file_lint",
            check_ruff_lint,
        )

        # Act
        result = validate_helper_files(
            workspace_context=workspace_context,
            project_context=project_context,
        )

        # Assert
        assert isinstance(result, Failure)
        check_mypy.assert_called_once()
        get_helper_file_paths.assert_called_with(
            project_context=project_context, existing_only=True
        )
        check_ruff_lint.assert_called_once_with(
            workspace_relative_file_path=helper_file_path,
            workspace_context=workspace_context,
        )

    def test_returns_failure_when_ruff_lint_validation_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))

        workspace_context = Mock()
        workspace_context.workspace_root.path = "/tmp"
        project_context = Mock()
        project_context.project_root = "/tmp"

        check_mypy = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        diagnostics = ("ruff lint validation error",)
        get_helper_file_paths = Mock(return_value=Success((helper_file_path,)))

        check_ruff_lint = Mock(
            return_value=Success(Mock(success=False, diagnostics=diagnostics))
        )

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_project_target",
            check_mypy,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.get_helper_file_paths",
            get_helper_file_paths,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_file_lint",
            check_ruff_lint,
        )

        # Act
        result = validate_helper_files(
            workspace_context=workspace_context,
            project_context=project_context,
        )

        # Assert
        assert isinstance(result, Failure)
        check_mypy.assert_called_once()
        get_helper_file_paths.assert_called_once()
        check_ruff_lint.assert_called_once_with(
            workspace_relative_file_path=helper_file_path,
            workspace_context=workspace_context,
        )

    def test_returns_failure_when_get_helper_file_paths_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange

        workspace_context = Mock()
        workspace_context.workspace_root.path = "/tmp"
        project_context = Mock()
        project_context.project_root = "/tmp"

        check_mypy = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        check_ruff_lint = Mock(return_value=Success(Mock(success=True, diagnostics=())))
        error = create_gyomu_error()
        get_helper_file_paths = Mock(return_value=Failure(error))

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_project_target",
            check_mypy,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.get_helper_file_paths",
            get_helper_file_paths,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers._internal.validate.check_file_lint",
            check_ruff_lint,
        )

        # Act
        result = validate_helper_files(
            workspace_context=workspace_context,
            project_context=project_context,
        )

        # Assert
        assert isinstance(result, Failure)
        check_mypy.assert_called_once_with(
            target=MypyTarget.TEST_SUPPORT,
            target_project_context=project_context,
            workspace_context=workspace_context,
        )
        get_helper_file_paths.assert_called_with(
            project_context=project_context, existing_only=True
        )
        check_ruff_lint.assert_not_called()
