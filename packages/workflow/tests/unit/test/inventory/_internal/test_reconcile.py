from pathlib import Path

from gyomu_schema.error.gyomu import GyomuError
from gyomu_schema.schemas.python.types import ProjectRelativePath
from gyomu_test.inventory.reconcile import TestInventoryReconcileResult
from gyomu_workflow.test.inventory._internal.reconcile import reconcile_package
from pytest_mock import MockerFixture
from returns.result import Failure, Success

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_analysis_error,
    create_workspace_project,
)
from packages.schema.test_support.config_helpers import create_test_file_configuration
from packages.test.test_support.helpers import create_gyomu_test_error


class TestReconcilePackage:
    def test_when_test_config_is_none(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        project_root_context = build_project_context(
            source_root=ProjectRelativePath(Path(""))
        )

        reconcile_result = TestInventoryReconcileResult(mismatches=())

        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_from_workspace",
            return_value=project_context,
        )
        initialize_project_context_mock = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_context",
            return_value=Success(project_root_context),
        )
        load_config = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.load_project_test_file_config",
            return_value=Success(None),
        )
        collect_source = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_source_inventory",
            return_value=Success(()),
        )
        collect_existing = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_existing_test_inventory",
            return_value=Success(()),
        )
        reconcile_mock = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.reconcile",
            return_value=reconcile_result,
        )

        result = reconcile_package(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
        )

        assert result == Success((reconcile_result, project_context))
        initialize_project_context_mock.assert_called_once_with(
            project_root=project_context.project_root,
            source_root=project_root_context.source_root,
        )
        load_config.assert_called_once_with(
            project_context=project_context, workspace_context=workspace_context
        )
        collect_source.assert_called_once_with(
            project_context,
            workspace_context,
            source_file_mappings=None,
        )
        collect_existing.assert_called_once_with(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )
        reconcile_mock.assert_called_once_with(
            existing=(),
            expected=(),
            project_root_path=project_context.project_root,
            independent_test_files=None,
            excluded_unit_test_targets=(),
        )

    def test_when_loading_test_config_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        project_root_context = build_project_context(
            source_root=ProjectRelativePath(Path(""))
        )
        error = create_gyomu_test_error()

        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_context",
            return_value=Success(project_root_context),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_from_workspace",
            return_value=project_context,
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.load_project_test_file_config",
            return_value=Failure(error),
        )
        collect_source = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_source_inventory",
        )
        collect_existing = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_existing_test_inventory",
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.wrap_gyomu_error",
            side_effect=lambda error, message: error,
        )

        result = reconcile_package(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
        )

        assert isinstance(result, Failure)
        assert result.failure() is error
        collect_source.assert_not_called()
        collect_existing.assert_not_called()

    def test_when_collecting_source_inventory_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()

        error = create_gyomu_test_error()
        project_root_context = build_project_context(
            source_root=ProjectRelativePath(Path(""))
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_context",
            return_value=Success(project_root_context),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_from_workspace",
            return_value=project_context,
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.load_project_test_file_config",
            return_value=Success(None),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_source_inventory",
            return_value=Failure(error),
        )
        collect_existing = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_existing_test_inventory",
        )
        wrap_error = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.wrap_gyomu_error",
            side_effect=lambda error, message: error,
        )

        result = reconcile_package(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
        )

        assert isinstance(result, Failure)
        assert result.failure() is error
        wrap_error.assert_called_once_with(
            error=error,
            message="fail to collect test inventories from source",
        )
        collect_existing.assert_not_called()

    def test_when_collecting_existing_test_inventory_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        error = create_gyomu_test_error()
        project_root_context = build_project_context(
            source_root=ProjectRelativePath(Path(""))
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_context",
            return_value=Success(project_root_context),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_from_workspace",
            return_value=project_context,
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.load_project_test_file_config",
            return_value=Success(None),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_source_inventory",
            return_value=Success(()),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_existing_test_inventory",
            return_value=Failure(error),
        )
        wrap_error = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.wrap_gyomu_error",
            side_effect=lambda error, message: error,
        )
        reconcile_mock = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.reconcile",
        )

        result = reconcile_package(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
        )

        assert isinstance(result, Failure)
        assert result.failure() is error
        wrap_error.assert_called_once_with(
            error=error,
            message="fail to gather existing test inventories",
        )
        reconcile_mock.assert_not_called()

    def test_when_test_config_exists(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()
        test_config = create_test_file_configuration()
        reconcile_result = TestInventoryReconcileResult(mismatches=())
        project_root_context = build_project_context(
            source_root=ProjectRelativePath(Path(""))
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_context",
            return_value=Success(project_root_context),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_from_workspace",
            return_value=project_context,
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.load_project_test_file_config",
            return_value=Success(test_config),
        )
        collect_source = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_source_inventory",
            return_value=Success(()),
        )
        collect_existing = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_existing_test_inventory",
            return_value=Success(()),
        )
        reconcile_mock = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.reconcile",
            return_value=reconcile_result,
        )

        result = reconcile_package(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
        )

        assert result == Success((reconcile_result, project_context))
        collect_source.assert_called_once_with(
            project_context,
            workspace_context,
            source_file_mappings=test_config.source_file_mappings,
        )
        collect_existing.assert_called_once_with(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=test_config.source_file_mappings,
        )
        reconcile_mock.assert_called_once_with(
            existing=(),
            expected=(),
            project_root_path=project_context.project_root,
            independent_test_files=test_config.independent_test_files,
            excluded_unit_test_targets=test_config.excluded_unit_test_targets,
        )

    def test_when_project_root_context_load_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context()
        workspace_project_context = create_workspace_project()
        project_context = build_project_context()

        error = create_analysis_error()
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_context",
            return_value=Failure(error),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.initialize_project_from_workspace",
            return_value=project_context,
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.load_project_test_file_config",
            return_value=Success(None),
        )
        mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_source_inventory",
            return_value=Failure(error),
        )
        collect_existing = mocker.patch(
            "gyomu_workflow.test.inventory._internal.reconcile.collect_existing_test_inventory",
        )

        result = reconcile_package(
            workspace_context=workspace_context,
            workspace_project_context=workspace_project_context,
        )

        assert isinstance(result, Failure)
        failure = result.failure()
        assert isinstance(failure, GyomuError)
        assert failure.__cause__ is error

        collect_existing.assert_not_called()
