from gyomu_python_analysis.analysis.initialize import get_project_root_context
from gyomu_schema.schemas.types import FullPath
from gyomu_schema.utility.fromatting import format_object
from gyomu_test.inventory.config import load_project_test_file_config
from gyomu_test.inventory.existing import collect_existing_test_inventory
from gyomu_test.inventory.expected import collect_source_inventory
from gyomu_test.inventory.reconcile import reconcile
from returns.result import Success

from packages.test.test_support.helpers import MONOREPO_FIXTURES_ROOT
from packages.test.tests.unit.helper.helpers import (
    get_project_context,
    get_workspace_context,
)


class TestReconcile:
    def test_schema(self) -> None:
        target_path = FullPath(MONOREPO_FIXTURES_ROOT)
        workspace_context = get_workspace_context(target_path)

        project_context = get_project_context(workspace_context, "gyomu-schema")
        project_root_context = get_project_root_context(project_context=project_context)
        load_result = load_project_test_file_config(
            project_context=project_context, workspace_context=workspace_context
        )
        assert isinstance(load_result, Success)
        test_config = load_result.unwrap()

        existing_result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=test_config.source_file_mappings
            if test_config is not None
            else None,
        )
        assert isinstance(existing_result, Success)
        existing_inventories = existing_result.unwrap()

        source_result = collect_source_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            source_file_mappings=test_config.source_file_mappings
            if test_config is not None
            else None,
        )
        assert isinstance(source_result, Success)
        source_inventories = source_result.unwrap()

        result = reconcile(
            existing=existing_inventories,
            expected=source_inventories,
            project_root_path=project_context.project_root,
            independent_test_files=test_config.independent_test_files
            if test_config is not None
            else None,
            excluded_unit_test_targets=test_config.excluded_unit_test_targets
            if test_config is not None
            else None,
        )
        print("Reconcile Result: Gyomu Schema")
        print(format_object(result, depth=7))
