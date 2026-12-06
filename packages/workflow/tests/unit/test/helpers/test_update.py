from pathlib import Path
from unittest.mock import Mock, call

import gyomu_workflow.test.helpers.update as helpers_module
from gyomu_schema.protocols.interaction import InteractionExecutor
from gyomu_schema.schemas.python.types import (
    ProjectRelativePath,
    PythonPath,
)
from gyomu_schema.schemas.types import FullPath
from gyomu_workflow.test.helpers.update import (
    _create_helper_inventory,
    _create_helper_inventory_item,
    _update_helper_inventory,
    _update_helper_inventory_item,
)
from pytest import MonkeyPatch
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_workspace_project,
    create_workspace_root,
)
from packages.schema.test_support.config_helpers import create_model_default
from packages.schema.test_support.helpers import (
    create_gyomu_error,
)
from packages.schema.test_support.testing_helpers import (
    create_existing_helper_inventory_item,
    create_helper_inventory_item,
    create_helper_reconcile_result,
    create_helper_update,
)
from packages.test.tests.unit.helper.helpers import create_gyomu_test_error


class TestCreateHelperInventoryItem:
    def test_returns_success_when_creation_succeeds(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        item = create_helper_inventory_item()
        workspace_context = Mock()
        workspace_context.root_project_context.project_root = Path("src")
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        model_default = create_model_default()
        referenced_types = (Mock(),)
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))
        temp_file_path = ProjectRelativePath(Path("src/dummy.py"))

        resolve_item = Mock(return_value=Success((model_default, referenced_types)))
        update_file = Mock(return_value=Success(helper_file_path))
        format_file_mock = Mock(return_value=Success(None))
        get_helper_file_path_mock = Mock(return_value=Success(helper_file_path))
        prepare_helper_file_for_update_mock = Mock(return_value=Success(temp_file_path))
        move_file = Mock(return_value=Success(None))
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.resolve_helper_inventory_item",
            resolve_item,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.get_helper_file_path",
            get_helper_file_path_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.prepare_helper_file_for_update",
            prepare_helper_file_for_update_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.update_helper_file",
            update_file,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.format_file",
            format_file_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.move_file",
            move_file,
        )

        # Act
        result = _create_helper_inventory_item(
            expected_item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert result == Success(None)

        resolve_item.assert_called_once_with(
            expected_item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
            existing_item=None,
        )
        get_helper_file_path_mock.assert_called_once_with(
            model_identity=item.target_identity,
            project_context=project_context,
        )
        prepare_helper_file_for_update_mock.assert_called_once_with(
            helper_file_full_path=helper_file_path,
            project_context=project_context,
            workspace_context=workspace_context,
        )
        update_file.assert_called_once_with(
            helper_file_path=temp_file_path,
            expected_item=item,
            workspace_context=workspace_context,
            model_default=model_default,
            referenced_types=referenced_types,
            existing_item=None,
            exclude_python_paths=(PythonPath("src.dummy"), PythonPath("helpers")),
        )
        format_file_mock.assert_called_once_with(
            workspace_relative_file_path=temp_file_path,
            workspace_context=workspace_context,
        )

    def test_returns_failure_when_resolving_inventory_item_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        item = create_helper_inventory_item()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        error = create_gyomu_error()
        resolve_item = Mock(return_value=Failure(error))
        update_file = Mock()
        format_file_mock = Mock()
        validate_file = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.resolve_helper_inventory_item",
            resolve_item,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.update_helper_file",
            update_file,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.format_file",
            format_file_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            validate_file,
        )

        # Act
        result = _create_helper_inventory_item(
            expected_item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert result == Failure(error)
        resolve_item.assert_called_once()
        update_file.assert_not_called()
        format_file_mock.assert_not_called()
        validate_file.assert_not_called()

    def test_returns_failure_when_updating_helper_file_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        item = create_helper_inventory_item()
        workspace_context = Mock()
        workspace_context.root_project_context.project_root = Path("src")
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))
        temp_file_path = ProjectRelativePath(Path("src/dummy.py"))
        model_default = create_model_default()
        referenced_types = (Mock(),)
        error = create_gyomu_test_error()
        get_helper_file_path_mock = Mock(return_value=Success(helper_file_path))
        prepare_helper_file_for_update_mock = Mock(return_value=Success(temp_file_path))
        resolve_item = Mock(return_value=Success((model_default, referenced_types)))
        update_file = Mock(return_value=Failure(error))
        format_file_mock = Mock()
        validate_file = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.resolve_helper_inventory_item",
            resolve_item,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.get_helper_file_path",
            get_helper_file_path_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.prepare_helper_file_for_update",
            prepare_helper_file_for_update_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.update_helper_file",
            update_file,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.format_file",
            format_file_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            validate_file,
        )

        # Act
        result = _create_helper_inventory_item(
            expected_item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert isinstance(result, Failure)
        assert result.failure().__cause__ is error
        resolve_item.assert_called_once()
        get_helper_file_path_mock.assert_called_once_with(
            model_identity=item.target_identity,
            project_context=project_context,
        )
        prepare_helper_file_for_update_mock.assert_called_once_with(
            helper_file_full_path=helper_file_path,
            project_context=project_context,
            workspace_context=workspace_context,
        )
        update_file.assert_called_once_with(
            helper_file_path=temp_file_path,
            expected_item=item,
            workspace_context=workspace_context,
            model_default=model_default,
            referenced_types=referenced_types,
            existing_item=None,
            exclude_python_paths=("src.dummy", "helpers"),
        )
        format_file_mock.assert_not_called()
        validate_file.assert_not_called()

    def test_returns_failure_when_formatting_helper_file_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        item = create_helper_inventory_item()
        workspace_context = Mock()
        workspace_context.root_project_context.project_root = Path("src")
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        model_default = create_model_default()
        referenced_types = (Mock(),)
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))
        temp_file_path = ProjectRelativePath(Path("src/dummy.py"))
        get_helper_file_path_mock = Mock(return_value=Success(helper_file_path))
        prepare_helper_file_for_update_mock = Mock(return_value=Success(temp_file_path))
        error = create_gyomu_error()
        format_error = create_gyomu_error()

        resolve_item = Mock(return_value=Success((model_default, referenced_types)))
        update_file = Mock(return_value=Success(helper_file_path))
        format_file_mock = Mock(return_value=Failure(error))
        wrap_error = Mock(return_value=format_error)
        validate_file = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.resolve_helper_inventory_item",
            resolve_item,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.get_helper_file_path",
            get_helper_file_path_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.prepare_helper_file_for_update",
            prepare_helper_file_for_update_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.update_helper_file",
            update_file,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.format_file",
            format_file_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.wrap_gyomu_error",
            wrap_error,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            validate_file,
        )

        # Act
        result = _create_helper_inventory_item(
            expected_item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert result == Failure(format_error)
        wrap_error.assert_called_once_with(
            error=error,
            message="fail to format file",
        )
        validate_file.assert_not_called()
        get_helper_file_path_mock.assert_called_once_with(
            model_identity=item.target_identity,
            project_context=project_context,
        )
        prepare_helper_file_for_update_mock.assert_called_once_with(
            helper_file_full_path=helper_file_path,
            project_context=project_context,
            workspace_context=workspace_context,
        )

    def test_returns_failure_when_get_helper_file_path_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        item = create_helper_inventory_item()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        model_default = create_model_default()
        referenced_types = (Mock(),)
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))
        temp_file_path = ProjectRelativePath(Path("src/dummy.py"))
        get_helper_file_path_mock = Mock(return_value=Failure(create_gyomu_error))
        prepare_helper_file_for_update_mock = Mock(return_value=Success(temp_file_path))
        error = create_gyomu_error()
        file_error = create_gyomu_error(message="fail to get helper file path")

        resolve_item = Mock(return_value=Success((model_default, referenced_types)))
        update_file = Mock(return_value=Success(helper_file_path))
        format_file_mock = Mock(return_value=Failure(error))
        wrap_error = Mock(return_value=file_error)
        validate_file = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.resolve_helper_inventory_item",
            resolve_item,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.get_helper_file_path",
            get_helper_file_path_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.prepare_helper_file_for_update",
            prepare_helper_file_for_update_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.update_helper_file",
            update_file,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.format_file",
            format_file_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.wrap_gyomu_error",
            wrap_error,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            validate_file,
        )

        # Act
        result = _create_helper_inventory_item(
            expected_item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert result == Failure(file_error)
        validate_file.assert_not_called()
        get_helper_file_path_mock.assert_called_once_with(
            model_identity=item.target_identity,
            project_context=project_context,
        )
        prepare_helper_file_for_update_mock.assert_not_called()

    def test_returns_failure_when_prepare_helper_file_for_update_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        item = create_helper_inventory_item()
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        model_default = create_model_default()
        referenced_types = (Mock(),)
        helper_file_path = ProjectRelativePath(Path("src/helpers.py"))
        temp_file_path = ProjectRelativePath(Path("src/dummy.py"))
        get_helper_file_path_mock = Mock(return_value=Success(temp_file_path))
        error = create_gyomu_error()
        prepare_helper_file_for_update_mock = Mock(return_value=Failure(error))
        file_error = create_gyomu_error(message="fail to get helper file path")

        resolve_item = Mock(return_value=Success((model_default, referenced_types)))
        update_file = Mock(return_value=Success(helper_file_path))
        format_file_mock = Mock(return_value=Failure(error))
        wrap_error = Mock(return_value=file_error)
        validate_file = Mock()

        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.resolve_helper_inventory_item",
            resolve_item,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.get_helper_file_path",
            get_helper_file_path_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.prepare_helper_file_for_update",
            prepare_helper_file_for_update_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.update_helper_file",
            update_file,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.format_file",
            format_file_mock,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.wrap_gyomu_error",
            wrap_error,
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            validate_file,
        )

        # Act
        result = _create_helper_inventory_item(
            expected_item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert result == Failure(error)
        validate_file.assert_not_called()
        get_helper_file_path_mock.assert_called_once_with(
            model_identity=item.target_identity,
            project_context=project_context,
        )
        prepare_helper_file_for_update_mock.assert_called_once_with(
            helper_file_full_path=temp_file_path,
            project_context=project_context,
            workspace_context=workspace_context,
        )


class TestCreateHelperInventory:
    def test_empty_create_returns_success(self) -> None:
        # Arrange
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        # Act
        result = _create_helper_inventory(
            create=(),
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert isinstance(result, Success)

    def test_returns_success_when_all_items_are_created(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        items = (
            create_helper_inventory_item(),
            create_helper_inventory_item(),
        )
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        create_item = Mock(return_value=Success(None))
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update._create_helper_inventory_item",
            create_item,
        )

        # Act
        result = _create_helper_inventory(
            create=items,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert result == Success(None)
        assert create_item.call_count == 2
        create_item.assert_any_call(
            expected_item=items[0],
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )
        create_item.assert_any_call(
            expected_item=items[1],
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

    def test_returns_failure_and_stops_processing_when_item_creation_fails(
        self,
        monkeypatch: MonkeyPatch,
    ) -> None:
        # Arrange
        items = (
            create_helper_inventory_item(),
            create_helper_inventory_item(),
            create_helper_inventory_item(),
        )
        workspace_context = Mock()
        project_context = Mock()
        config_manager = Mock()
        interaction = Mock()

        error = create_gyomu_error()
        create_item = Mock(
            side_effect=[
                Success(None),
                Failure(error),
            ]
        )
        monkeypatch.setattr(
            "gyomu_workflow.test.helpers.update._create_helper_inventory_item",
            create_item,
        )

        # Act
        result = _create_helper_inventory(
            create=items,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert result == Failure(error)
        assert create_item.call_count == 2
        create_item.assert_any_call(
            expected_item=items[0],
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )
        create_item.assert_any_call(
            expected_item=items[1],
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )


class TestUpdateHelperInventories:
    def test_result_is_empty(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        reconcile_result = create_helper_reconcile_result()

        mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=Success((reconcile_result, project_context)),
        )
        create_mock = mocker.patch.object(
            helpers_module,
            "_create_helper_inventory",
        )
        config_manager_mock = mocker.patch.object(
            helpers_module,
            "ConfigManager",
        )
        validate_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
        )

        interaction = Mock(spec=InteractionExecutor)

        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        assert result == Success(None)
        create_mock.assert_not_called()
        config_manager_mock.assert_called_once_with()
        validate_mock.assert_not_called()

    def test_create_success(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        reconcile_result = create_helper_reconcile_result(
            create=(create_helper_inventory_item(),),
        )
        mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=Success((reconcile_result, project_context)),
        )

        config_manager_mock = mocker.patch.object(
            helpers_module,
            "ConfigManager",
        )
        create_mock = mocker.patch.object(
            helpers_module,
            "_create_helper_inventory",
            return_value=Success(None),
        )
        mocker.patch(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            return_value=Success(None),
        )

        interaction = Mock(spec=InteractionExecutor)

        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        assert result == Success(None)

        config_manager = config_manager_mock.return_value
        create_mock.assert_called_once_with(
            create=reconcile_result.create,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

    def test_create_failure(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        reconcile_result = create_helper_reconcile_result(
            create=(create_helper_inventory_item(),),
        )
        mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=Success((reconcile_result, project_context)),
        )

        mocker.patch.object(
            helpers_module,
            "ConfigManager",
        )

        error = create_gyomu_error("create failed")
        failure = Failure(error)
        create_mock = mocker.patch.object(
            helpers_module,
            "_create_helper_inventory",
            return_value=failure,
        )

        interaction = Mock(spec=InteractionExecutor)

        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        assert result is failure
        create_mock.assert_called_once()

    def test_reconcile_failure(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()

        error = create_gyomu_error("reconcile failed")
        failure = Failure(error)

        reconcile_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=failure,
        )
        create_mock = mocker.patch.object(
            helpers_module,
            "_create_helper_inventory",
        )
        config_manager_mock = mocker.patch.object(
            helpers_module,
            "ConfigManager",
        )

        interaction = Mock(spec=InteractionExecutor)

        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        assert result is failure

        reconcile_mock.assert_called_once_with(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
        )
        create_mock.assert_not_called()
        config_manager_mock.assert_not_called()

    def test_logs_warning_for_delete_candidates(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        delete_candidate = create_existing_helper_inventory_item()
        reconcile_result = create_helper_reconcile_result(
            delete_candidates=(delete_candidate,),
        )

        mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=Success((reconcile_result, project_context)),
        )
        mocker.patch.object(helpers_module, "ConfigManager")
        warning_mock = mocker.patch.object(helpers_module.logger, "warning")
        update_mock = mocker.patch.object(
            helpers_module,
            "_update_helper_inventory",
            return_value=Success(None),
        )

        interaction = Mock(spec=InteractionExecutor)

        # Act
        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        # Assert
        assert result == Success(None)
        warning_mock.assert_called_once_with(
            message=(
                f"{delete_candidate.function_name} for "
                f"{delete_candidate.target_identity.symbol_id} "
                "is not appropriate candiate. Please check"
            )
        )
        update_mock.assert_not_called()

    def test_update_success(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        update_item = create_helper_update()
        reconcile_result = create_helper_reconcile_result(
            update=(update_item,),
        )

        mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=Success((reconcile_result, project_context)),
        )
        config_manager_mock = mocker.patch.object(
            helpers_module,
            "ConfigManager",
        )
        update_mock = mocker.patch.object(
            helpers_module,
            "_update_helper_inventory",
            return_value=Success(None),
        )
        mocker.patch(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            return_value=Success(None),
        )

        interaction = Mock(spec=InteractionExecutor)

        # Act
        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        # Assert
        assert result == Success(None)

        update_mock.assert_called_once_with(
            update=reconcile_result.update,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager_mock.return_value,
            interaction=interaction,
        )

    def test_update_failure(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        reconcile_result = create_helper_reconcile_result(
            update=(create_helper_update(),),
        )

        mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=Success((reconcile_result, project_context)),
        )
        mocker.patch.object(
            helpers_module,
            "ConfigManager",
        )

        failure = Failure(create_gyomu_error("update failed"))
        update_mock = mocker.patch.object(
            helpers_module,
            "_update_helper_inventory",
            return_value=failure,
        )

        interaction = Mock(spec=InteractionExecutor)

        # Act
        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        # Assert
        assert result is failure
        update_mock.assert_called_once()

    def test_validates_all_helper_files_after_create(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        reconcile_result = create_helper_reconcile_result(
            create=(create_helper_inventory_item(),),
        )
        mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=Success((reconcile_result, project_context)),
        )
        mocker.patch.object(helpers_module, "ConfigManager")
        mocker.patch.object(
            helpers_module,
            "_create_helper_inventory",
            return_value=Success(None),
        )

        validate_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            return_value=Success(None),
        )

        interaction = Mock(spec=InteractionExecutor)

        # Act
        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        # Assert
        assert result == Success(None)
        assert validate_mock.call_count == 1

    def test_returns_failure_when_validating_helper_file_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        reconcile_result = create_helper_reconcile_result(
            create=(create_helper_inventory_item(),),
        )
        mocker.patch(
            "gyomu_workflow.test.helpers.update.reconcile_package",
            return_value=Success((reconcile_result, project_context)),
        )
        mocker.patch.object(helpers_module, "ConfigManager")
        mocker.patch.object(
            helpers_module,
            "_create_helper_inventory",
            return_value=Success(None),
        )

        error = create_gyomu_error("validation failed")
        validate_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update.validate_helper_files",
            return_value=Failure(error),
        )

        interaction = Mock(spec=InteractionExecutor)

        # Act
        result = helpers_module.update_helper_inventories(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
            interaction=interaction,
        )

        # Assert
        assert isinstance(result, Failure)
        assert result.failure() == error
        validate_mock.assert_called_once_with(
            workspace_context=workspace_context,
            project_context=project_context,
        )


class TestUpdateHelperInventoryItem:
    def test_returns_failure_when_resolve_and_update_helper_inventory_item_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        item = create_helper_update()
        workspace_context = build_workspace_context()
        project_context = build_project_context()
        config_manager = Mock()
        interaction = Mock()
        error = create_gyomu_error()

        resolve_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update._resolve_and_update_helper_inventory_item",
            return_value=Failure(error),
        )

        # Act
        result = _update_helper_inventory_item(
            item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        resolve_existing_item = (
            None
            if item.existing.function_name != item.expected.function_name
            else item.existing
        )
        # Assert
        assert isinstance(result, Failure)
        assert result.failure() == error
        resolve_mock.assert_called_once_with(
            expected_item=item.expected,
            existing_item=item.existing,
            resolve_existing_item=resolve_existing_item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

    def test_returns_success(
        self,
        mocker: MockerFixture,
    ) -> None:
        item = create_helper_update()
        workspace_context = build_workspace_context()
        project_context = build_project_context()
        config_manager = Mock()
        interaction = Mock()

        resolve_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update._resolve_and_update_helper_inventory_item",
            return_value=Success(None),
        )

        # Act
        result = _update_helper_inventory_item(
            item=item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        resolve_existing_item = (
            None
            if item.existing.function_name != item.expected.function_name
            else item.existing
        )
        # Assert
        assert isinstance(result, Success)
        resolve_mock.assert_called_once_with(
            expected_item=item.expected,
            existing_item=item.existing,
            resolve_existing_item=resolve_existing_item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )


class TestUpdateHelperInventory:
    def test_returns_failure_when_updating_an_item_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        first_item = create_helper_update()
        second_item = create_helper_update()
        update = (first_item, second_item)
        workspace_context = build_workspace_context()
        project_context = build_project_context()
        config_manager = Mock()
        interaction = Mock()
        error = create_gyomu_error()

        update_item_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update._update_helper_inventory_item",
            return_value=Failure(error),
        )

        # Act
        result = _update_helper_inventory(
            update=update,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert isinstance(result, Failure)
        assert result.failure() == error
        update_item_mock.assert_called_once_with(
            item=first_item,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

    def test_returns_success_when_all_items_are_updated(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        first_item = create_helper_update()
        second_item = create_helper_update()
        update = (first_item, second_item)
        workspace_context = build_workspace_context()
        project_context = build_project_context()
        config_manager = Mock()
        interaction = Mock()

        update_item_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update._update_helper_inventory_item",
            side_effect=[Success(None), Success(None)],
        )

        # Act
        result = _update_helper_inventory(
            update=update,
            workspace_context=workspace_context,
            project_context=project_context,
            config_manager=config_manager,
            interaction=interaction,
        )

        # Assert
        assert result == Success(None)
        assert update_item_mock.call_args_list == [
            call(
                item=first_item,
                workspace_context=workspace_context,
                project_context=project_context,
                config_manager=config_manager,
                interaction=interaction,
            ),
            call(
                item=second_item,
                workspace_context=workspace_context,
                project_context=project_context,
                config_manager=config_manager,
                interaction=interaction,
            ),
        ]

    def test_returns_success_when_update_is_empty(
        self,
        mocker: MockerFixture,
    ) -> None:
        # Arrange
        update_item_mock = mocker.patch(
            "gyomu_workflow.test.helpers.update._update_helper_inventory_item",
        )

        # Act
        result = _update_helper_inventory(
            update=(),
            workspace_context=build_workspace_context(),
            project_context=build_project_context(),
            config_manager=Mock(),
            interaction=Mock(),
        )

        # Assert
        assert result == Success(None)
        update_item_mock.assert_not_called()
