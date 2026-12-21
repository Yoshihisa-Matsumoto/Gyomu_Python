from pathlib import Path

from gyomu_python_analysis.error.analysis import AnalysisError
from gyomu_python_analysis.project.context import ProjectContext
from gyomu_schema.option.analysis import AnalysisOption
from gyomu_schema.schemas.python.file_analysis import FileAnalysisContext
from gyomu_schema.schemas.python.symbol_base import DeclarationKind
from gyomu_schema.schemas.python.types import (
    DeclarationId,
    DeclarationIdentity,
    ProjectRelativePath,
    SymbolId,
)
from gyomu_schema.schemas.python.visibility import Visibility
from gyomu_schema.schemas.types import FullPath
from gyomu_test.error.test import GyomuTestError
from gyomu_test.inventory.expected import (
    _build_test_class_identity,
    _build_test_class_name,
    _build_test_file_paths,
    _build_test_file_paths_per_mode,
    _build_test_item,
    _get_target_test_file_mappings,
    collect_source_inventory,
)
from pytest import fixture
from pytest_mock import MockerFixture
from returns.result import Failure, Result, Success

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_package_root,
    create_resolve_error,
    create_workspace_root,
)
from packages.schema.test_support.config_helpers import (
    create_source_file_mapping,
    create_test_file_mapping,
    create_test_file_mapping_criteria_for_methods,
    create_test_file_mapping_criteria_for_symbols,
)
from packages.schema.test_support.python_helpers import (
    create_class_analysis,
    create_declaration_identity,
    create_file_analysis_context,
    create_function_analysis,
    create_inner_class_analysis,
    create_method_analysis,
    create_module_analysis,
    create_type_alias_analysis,
    create_variable_analysis,
    simple_create_declaration_identity,
)
from packages.schema.test_support.python_type_helpers import create_type_analysis
from packages.schema.test_support.testing_helpers import create_test_item


@fixture
def project_context() -> ProjectContext:
    return build_project_context()


class TestBuildTestClassName:
    def test_for_function(self) -> None:
        identity = simple_create_declaration_identity("my_package.user::create_user")

        assert (
            _build_test_class_name(identity, DeclarationKind.FUNCTION)
            == "TestCreateUser"
        )

    def test_for_private_function(self) -> None:
        identity = simple_create_declaration_identity("my_package.user::_create_user")

        assert (
            _build_test_class_name(identity, DeclarationKind.FUNCTION)
            == "TestCreateUser"
        )

    def test_for_class(self) -> None:
        identity = simple_create_declaration_identity("my_package.user::User")

        assert _build_test_class_name(identity, DeclarationKind.CLASS) == "TestUser"

    def test_for_method(self) -> None:
        identity = create_declaration_identity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::validate_user"),
        )

        assert (
            _build_test_class_name(identity, DeclarationKind.METHOD)
            == "TestUser_ValidateUser"
        )

    def test_for_method_with_snake_case_class_name(self) -> None:
        identity = create_declaration_identity(
            symbol_id=SymbolId("my_package.user::admin_user"),
            declaration_id=DeclarationId(".::validate_user"),
        )

        assert (
            _build_test_class_name(identity, DeclarationKind.METHOD)
            == "TestAdminUser_ValidateUser"
        )

    def test_for_private_method(self) -> None:
        identity = create_declaration_identity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::_validate_user"),
        )

        assert (
            _build_test_class_name(identity, DeclarationKind.METHOD)
            == "TestUser_ValidateUser"
        )

    def test_for_method_with_multiple_words(self) -> None:
        identity = DeclarationIdentity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::to_dict"),
        )

        assert (
            _build_test_class_name(identity, DeclarationKind.METHOD)
            == "TestUser_ToDict"
        )

    def test_for_class_with_multiple_words(self) -> None:
        identity = DeclarationIdentity(
            symbol_id=SymbolId("my_package.user::AdvancedUser"),
            declaration_id=DeclarationId(".::to_dict"),
        )

        assert (
            _build_test_class_name(identity, DeclarationKind.CLASS)
            == "TestAdvancedUser_ToDict"
        )

    def test_for_variable(self) -> None:
        identity = DeclarationIdentity(
            symbol_id=SymbolId("my_package.user::LLM_CONTEXT_SECTION_PROMPT_MAP"),
            declaration_id=DeclarationId("."),
        )

        assert (
            _build_test_class_name(identity, DeclarationKind.VARIABLE)
            == "TestLlmContextSectionPromptMap"
        )


class TestGetTargetTestFileMappings:
    def test_success_when_source_file_mapping_is_none(
        self,
    ) -> None:
        result = _get_target_test_file_mappings(
            source_file_mapping=None,
            symbol=create_function_analysis(
                name="validate_user",
                identity=create_declaration_identity(
                    symbol_id=SymbolId("package.user::validate_user"),
                    declaration_id=DeclarationId("."),
                ),
            ),
            test_mode="unit",
        )

        assert result == ()

    def test_success_when_test_mode_is_not_configured(
        self,
    ) -> None:
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (),
            },
        )

        result = _get_target_test_file_mappings(
            source_file_mapping=source_file_mapping,
            symbol=create_function_analysis(
                name="validate_user",
                identity=create_declaration_identity(
                    symbol_id=SymbolId("package.user::validate_user"),
                    declaration_id=DeclarationId("."),
                ),
            ),
            test_mode="integration",
        )

        assert result == ()

    def test_success_when_only_matching_symbol_mappings_exist(
        self,
    ) -> None:
        symbol_id = SymbolId("package.user::validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=symbol_id,
                declaration_id=DeclarationId("."),
            ),
        )
        matching_mapping = create_test_file_mapping(
            file=Path("test_user_custom.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        non_matching_mapping = create_test_file_mapping(
            file=Path("test_account.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(SymbolId("package.account::validate_account"),),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (matching_mapping, non_matching_mapping),
            },
        )

        result = _get_target_test_file_mappings(
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="unit",
        )

        assert result == (matching_mapping,)

    def test_success_when_only_matching_method_mappings_exist(
        self,
    ) -> None:
        symbol_id = SymbolId("package.user::User")
        declaration_id = DeclarationId("validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=symbol_id,
                declaration_id=declaration_id,
            ),
        )
        matching_mapping = create_test_file_mapping(
            file=Path("test_user_custom.py"),
            criteria=create_test_file_mapping_criteria_for_methods(
                target_symbol_id=symbol_id,
                target_declaration_ids=(declaration_id,),
            ),
        )
        non_matching_mapping = create_test_file_mapping(
            file=Path("test_user_other.py"),
            criteria=create_test_file_mapping_criteria_for_methods(
                target_symbol_id=symbol_id,
                target_declaration_ids=(DeclarationId("other_method"),),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (matching_mapping, non_matching_mapping),
            },
        )

        result = _get_target_test_file_mappings(
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="unit",
        )

        assert result == (matching_mapping,)

    def test_success_when_method_symbol_id_does_not_match(
        self,
    ) -> None:
        declaration_id = DeclarationId("validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=SymbolId("package.user::User"),
                declaration_id=declaration_id,
            ),
        )
        non_matching_mapping = create_test_file_mapping(
            file=Path("test_user_other.py"),
            criteria=create_test_file_mapping_criteria_for_methods(
                target_symbol_id=SymbolId("package.account::Account"),
                target_declaration_ids=(declaration_id,),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (non_matching_mapping,),
            },
        )

        result = _get_target_test_file_mappings(
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="unit",
        )

        assert result == ()

    def test_success_when_integration_mode_is_specified(
        self,
    ) -> None:
        symbol_id = SymbolId("package.user::validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=symbol_id,
                declaration_id=DeclarationId("."),
            ),
        )
        unit_mapping = create_test_file_mapping(
            file=Path("test_user_unit.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        integration_mapping = create_test_file_mapping(
            file=Path("test_user_integration.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (unit_mapping,),
                "integration": (integration_mapping,),
            },
        )

        result = _get_target_test_file_mappings(
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="integration",
        )

        assert result == (integration_mapping,)


class TestBuildTestFilePathsPerMode:
    def test_success_when_unit_mode_and_no_mapping(
        self, project_context: ProjectContext
    ) -> None:
        result = _build_test_file_paths_per_mode(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=None,
            symbol=create_function_analysis(
                name="validate_user",
                identity=create_declaration_identity(
                    symbol_id=SymbolId("package.user::validate_user"),
                    declaration_id=DeclarationId("."),
                ),
            ),
            test_mode="unit",
        )

        assert result == (ProjectRelativePath(Path("tests/unit/test_user.py")),)

    def test_success_when_integration_mode_and_no_mapping(
        self, project_context: ProjectContext
    ) -> None:
        result = _build_test_file_paths_per_mode(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=None,
            symbol=create_function_analysis(
                name="validate_user",
                identity=create_declaration_identity(
                    symbol_id=SymbolId("package.user::validate_user"),
                    declaration_id=DeclarationId("."),
                ),
            ),
            test_mode="integration",
        )

        assert result == ()

    def test_success_when_unit_mode_and_mapping_exists(
        self, project_context: ProjectContext
    ) -> None:
        symbol_id = SymbolId("package.user::validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=symbol_id,
                declaration_id=DeclarationId("."),
            ),
        )
        mapping = create_test_file_mapping(
            file=Path("test_user_custom.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (mapping,),
            },
        )

        result = _build_test_file_paths_per_mode(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="unit",
        )

        assert result == (ProjectRelativePath(Path("tests/unit/test_user_custom.py")),)

    def test_success_when_integration_mode_and_mapping_exists(
        self, project_context: ProjectContext
    ) -> None:
        symbol_id = SymbolId("package.user::validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=symbol_id,
                declaration_id=DeclarationId("."),
            ),
        )
        mapping = create_test_file_mapping(
            file=Path("test_user_integration.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "integration": (mapping,),
            },
        )

        result = _build_test_file_paths_per_mode(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="integration",
        )

        assert result == (
            ProjectRelativePath(Path("tests/integration/test_user_integration.py")),
        )

    def test_success_when_multiple_mappings_match(
        self, project_context: ProjectContext
    ) -> None:
        symbol_id = SymbolId("package.user::validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=symbol_id,
                declaration_id=DeclarationId("."),
            ),
        )
        first_mapping = create_test_file_mapping(
            file=Path("test_user_basic.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        second_mapping = create_test_file_mapping(
            file=Path("test_user_extended.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (first_mapping, second_mapping),
            },
        )

        result = _build_test_file_paths_per_mode(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="unit",
        )

        assert result == (
            ProjectRelativePath(Path("tests/unit/test_user_basic.py")),
            ProjectRelativePath(Path("tests/unit/test_user_extended.py")),
        )

    def test_success_when_no_mapping_matches_symbol_in_unit_mode(
        self, project_context: ProjectContext
    ) -> None:
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=SymbolId("package.user::validate_user"),
                declaration_id=DeclarationId("."),
            ),
        )
        mapping = create_test_file_mapping(
            file=Path("test_account.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(SymbolId("package.account::validate_account"),),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (mapping,),
            },
        )

        result = _build_test_file_paths_per_mode(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="unit",
        )

        assert result == (ProjectRelativePath(Path("tests/unit/test_user.py")),)

    def test_success_when_no_mapping_matches_symbol_in_integration_mode(
        self, project_context: ProjectContext
    ) -> None:
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=SymbolId("package.user::validate_user"),
                declaration_id=DeclarationId("."),
            ),
        )
        mapping = create_test_file_mapping(
            file=Path("test_account.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(SymbolId("package.account::validate_account"),),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "integration": (mapping,),
            },
        )

        result = _build_test_file_paths_per_mode(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=source_file_mapping,
            symbol=symbol,
            test_mode="integration",
        )

        assert result == ()


class TestBuildTestFilePaths:
    def test_success_when_no_mapping_exists(
        self, project_context: ProjectContext
    ) -> None:
        result = _build_test_file_paths(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=None,
            symbol=create_function_analysis(
                name="validate_user",
                identity=create_declaration_identity(
                    symbol_id=SymbolId("package.user::validate_user"),
                    declaration_id=DeclarationId("."),
                ),
            ),
        )

        assert result == (
            (ProjectRelativePath(Path("tests/unit/test_user.py")), "unit"),
        )

    def test_success_when_unit_and_integration_mappings_exist(
        self, project_context: ProjectContext
    ) -> None:
        symbol_id = SymbolId("package.user::validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=symbol_id,
                declaration_id=DeclarationId("."),
            ),
        )
        unit_mapping = create_test_file_mapping(
            file=Path("test_user_custom.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        integration_mapping = create_test_file_mapping(
            file=Path("test_user_integration.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (unit_mapping,),
                "integration": (integration_mapping,),
            },
        )

        result = _build_test_file_paths(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=source_file_mapping,
            symbol=symbol,
        )

        assert result == (
            (
                ProjectRelativePath(Path("tests/unit/test_user_custom.py")),
                "unit",
            ),
            (
                ProjectRelativePath(Path("tests/integration/test_user_integration.py")),
                "integration",
            ),
        )

    def test_success_when_multiple_mappings_exist_for_both_modes(
        self, project_context: ProjectContext
    ) -> None:
        symbol_id = SymbolId("package.user::validate_user")
        symbol = create_function_analysis(
            name="validate_user",
            identity=create_declaration_identity(
                symbol_id=symbol_id,
                declaration_id=DeclarationId("."),
            ),
        )

        unit_mapping_1 = create_test_file_mapping(
            file=Path("test_user_basic.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        unit_mapping_2 = create_test_file_mapping(
            file=Path("test_user_extended.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        integration_mapping_1 = create_test_file_mapping(
            file=Path("test_user_api.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )
        integration_mapping_2 = create_test_file_mapping(
            file=Path("test_user_database.py"),
            criteria=create_test_file_mapping_criteria_for_symbols(
                target_symbol_ids=(symbol_id,),
            ),
        )

        source_file_mapping = create_source_file_mapping(
            test_files_by_mode={
                "unit": (unit_mapping_1, unit_mapping_2),
                "integration": (integration_mapping_1, integration_mapping_2),
            },
        )

        result = _build_test_file_paths(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            project_context=project_context,
            source_file_mapping=source_file_mapping,
            symbol=symbol,
        )

        assert result == (
            (
                ProjectRelativePath(Path("tests/unit/test_user_basic.py")),
                "unit",
            ),
            (
                ProjectRelativePath(Path("tests/unit/test_user_extended.py")),
                "unit",
            ),
            (
                ProjectRelativePath(Path("tests/integration/test_user_api.py")),
                "integration",
            ),
            (
                ProjectRelativePath(Path("tests/integration/test_user_database.py")),
                "integration",
            ),
        )


class TestExpectedBuildTestClassIdentity:
    def test_simple(self) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project"))
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        identity = _build_test_class_identity(
            test_file_path=ProjectRelativePath(
                Path("tests/unit/my_package/test_user.py")
            ),
            source_identity=simple_create_declaration_identity("my_package.user::User"),
            project_context=project_context,
            workspace_context=workspace_context,
            symbol_kind=DeclarationKind.CLASS,
        )
        assert identity.symbol_id == SymbolId(
            "packages.project.tests.unit.my_package.test_user::TestUser"
        )


class TestExpectedBuildTestItem:
    def test_function(self) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project"))
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        item = _build_test_item(
            source_identity=simple_create_declaration_identity(
                "my_package.user::validate"
            ),
            test_file_path=ProjectRelativePath(
                Path("tests/unit/my_package/test_user.py")
            ),
            project_context=project_context,
            workspace_context=workspace_context,
            test_kind="unit",
            symbol_kind=DeclarationKind.FUNCTION,
        )
        assert item == create_test_item(
            test_file_path=ProjectRelativePath(
                Path("tests/unit/my_package/test_user.py")
            ),
            test_cases=(),
            test_class_identity=simple_create_declaration_identity(
                "packages.project.tests.unit.my_package.test_user::TestValidate"
            ),
            test_kind="unit",
        )

    def test_integration_function(self) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project"))
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        item = _build_test_item(
            source_identity=simple_create_declaration_identity(
                "my_package.user::validate"
            ),
            test_file_path=ProjectRelativePath(
                Path("tests/integration/my_package/test_user.py")
            ),
            project_context=project_context,
            workspace_context=workspace_context,
            test_kind="integration",
            symbol_kind=DeclarationKind.FUNCTION,
        )
        assert item == create_test_item(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/my_package/test_user.py")
            ),
            test_cases=(),
            test_class_identity=simple_create_declaration_identity(
                "packages.project.tests.integration.my_package.test_user::TestValidate"
            ),
            test_kind="integration",
        )


class TestCollectSourceInventory:
    def test_success_simple_function(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        target_function = create_function_analysis(
            name="validate",
            identity=simple_create_declaration_identity("my_package.user::validate"),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(symbols=(target_function,))
                )
            ),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1
        inventory = inventories[0]

        assert inventory.source_file_path == ProjectRelativePath(
            Path("src/my_package/user.py")
        )
        assert not inventory.unknown_cases
        assert len(inventory.items)
        source_item = inventory.items[0]
        assert source_item.target_symbol == target_function

        item = source_item.test_items[0]
        assert item.test_file_path == ProjectRelativePath(
            Path("tests/unit/test_user.py")
        )
        assert item.test_kind == "unit"
        assert item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.test_user::TestValidate"
        )

    def test_success_pydantic_basemodel_class(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        target_class = create_class_analysis(
            name="validate",
            identity=simple_create_declaration_identity("my_package.user::User"),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(symbols=(target_class,))
                )
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_pydantic_basemodel",
            return_value=Success(True),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1
        inventory = inventories[0]

        assert inventory.source_file_path == ProjectRelativePath(
            Path("src/my_package/user.py")
        )
        assert not inventory.unknown_cases
        assert len(inventory.items)
        source_item = inventory.items[0]
        assert source_item.target_symbol == target_class
        item = source_item.test_items[0]
        assert item.test_file_path == ProjectRelativePath(
            Path("tests/unit/test_user.py")
        )
        assert item.test_kind == "unit"
        assert item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.test_user::TestUser"
        )

    def test_success_class_with_function(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )

        target_method = create_method_analysis(
            name="validate",
            identity=create_declaration_identity(
                symbol_id=SymbolId("my_package.user::User"),
                declaration_id=DeclarationId(".::validate"),
            ),
        )
        target_class = create_class_analysis(
            name="validate",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(target_method,),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(symbols=(target_class,))
                )
            ),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1
        inventory = inventories[0]

        assert inventory.source_file_path == ProjectRelativePath(
            Path("src/my_package/user.py")
        )
        assert not inventory.unknown_cases
        assert len(inventory.items)
        source_item = inventory.items[0]
        assert source_item.target_symbol == target_method
        item = source_item.test_items[0]
        assert item.test_file_path == ProjectRelativePath(
            Path("tests/unit/test_user.py")
        )
        assert item.test_kind == "unit"
        assert item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.test_user::TestUser_Validate"
        )

    def test_return_empty_when_class_with_init_only(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(
                        symbols=(
                            create_class_analysis(
                                name="validate",
                                identity=simple_create_declaration_identity(
                                    "my_package.user::User"
                                ),
                                methods=(
                                    create_method_analysis(
                                        name="__init__",
                                        identity=create_declaration_identity(
                                            symbol_id=SymbolId("my_package.user::User"),
                                            declaration_id=DeclarationId(".::__init__"),
                                        ),
                                    ),
                                ),
                            ),
                        )
                    )
                )
            ),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 0

    def test_success_class_with_multiple_methods(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        target_method_validate = create_method_analysis(
            name="validate",
            identity=create_declaration_identity(
                symbol_id=SymbolId("my_package.user::User"),
                declaration_id=DeclarationId(".::validate"),
            ),
        )
        target_method_to_dict = create_method_analysis(
            name="to_dict",
            identity=create_declaration_identity(
                symbol_id=SymbolId("my_package.user::User"),
                declaration_id=DeclarationId(".::to_dict"),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(
                        symbols=(
                            create_class_analysis(
                                name="User",
                                identity=simple_create_declaration_identity(
                                    "my_package.user::User"
                                ),
                                methods=(
                                    target_method_validate,
                                    target_method_to_dict,
                                ),
                            ),
                        )
                    )
                ),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_pydantic_basemodel",
            return_value=Success(False),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 2

        source_item = inventory.items[0]
        assert source_item.target_symbol == target_method_validate

        validate_item = source_item.test_items[0]

        assert validate_item.test_file_path == ProjectRelativePath(
            Path("tests/unit/test_user.py")
        )
        assert validate_item.test_kind == "unit"
        assert validate_item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.test_user::TestUser_Validate"
        )
        assert not validate_item.test_cases

        source_item2 = inventory.items[1]
        assert source_item2.target_symbol == target_method_to_dict

        to_dict_item = source_item2.test_items[0]

        assert to_dict_item.test_file_path == ProjectRelativePath(
            Path("tests/unit/test_user.py")
        )
        assert to_dict_item.test_kind == "unit"
        assert to_dict_item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.test_user::TestUser_ToDict"
        )
        assert not to_dict_item.test_cases

    def test_success_pydantic_basemodel_with_methods(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        target_method = create_method_analysis(
            name="validate",
            identity=create_declaration_identity(
                symbol_id=SymbolId("my_package.user::User"),
                declaration_id=DeclarationId(".::validate"),
            ),
        )
        target_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(target_method,),
        )
        first_test_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        second_test_path = ProjectRelativePath(
            Path("tests/integration/test_user_integration.py")
        )

        mocker.patch(
            "gyomu_test.inventory.expected._build_test_file_paths",
            return_value=((first_test_path, "unit"), (second_test_path, "integration")),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(symbols=(target_class,))
                ),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_pydantic_basemodel",
            return_value=Success(True),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 2

        source_item = inventory.items[0]
        assert source_item.target_symbol == target_class

        items_by_identity = {
            item.target_symbol.identity: item for item in inventory.items
        }

        model_item = items_by_identity[target_class.identity]
        method_item = items_by_identity[target_method.identity]

        assert len(model_item.test_items) == 2
        assert tuple(item.test_file_path for item in model_item.test_items) == (
            first_test_path,
            second_test_path,
        )

        assert tuple(item.test_kind for item in model_item.test_items) == (
            "unit",
            "integration",
        )

        assert tuple(item.test_class_identity for item in model_item.test_items) == (
            simple_create_declaration_identity(
                "packages.project.tests.unit.test_user::TestUser"
            ),
            simple_create_declaration_identity(
                "packages.project.tests.integration.test_user_integration::TestUser"
            ),
        )

        assert all(not item.test_cases for item in model_item.test_items)

        assert len(method_item.test_items) == 2
        assert tuple(item.test_file_path for item in method_item.test_items) == (
            first_test_path,
            second_test_path,
        )

        assert tuple(item.test_kind for item in method_item.test_items) == (
            "unit",
            "integration",
        )

        assert tuple(item.test_class_identity for item in method_item.test_items) == (
            simple_create_declaration_identity(
                "packages.project.tests.unit.test_user::TestUser_Validate"
            ),
            simple_create_declaration_identity(
                "packages.project.tests.integration.test_user_integration::TestUser_Validate"
            ),
        )

        assert all(not item.test_cases for item in method_item.test_items)

    def test_success_pydantic_basemodel_with_init_only(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        target_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(
                create_method_analysis(
                    name="__init__",
                    identity=create_declaration_identity(
                        symbol_id=SymbolId("my_package.user::User"),
                        declaration_id=DeclarationId(".::__init__"),
                    ),
                ),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(symbols=(target_class,))
                ),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_pydantic_basemodel",
            return_value=Success(True),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 1

        source_item = inventory.items[0]
        assert source_item.target_symbol == target_class

        model_item = source_item.test_items[0]

        assert model_item.test_file_path == ProjectRelativePath(
            Path("tests/unit/test_user.py")
        )
        assert model_item.test_kind == "unit"
        assert model_item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.test_user::TestUser"
        )
        assert not model_item.test_cases

        create_resolve_error()

    def test_failure_inherits_from_pydantic_basemodel(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(
                        symbols=(
                            create_class_analysis(
                                name="User",
                                identity=simple_create_declaration_identity(
                                    "my_package.user::User"
                                ),
                            ),
                        )
                    )
                ),
            ),
        )
        error = create_resolve_error()
        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_pydantic_basemodel",
            return_value=Failure(error),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Failure)
        failure = result.failure()
        assert isinstance(failure, GyomuTestError)
        assert failure.__cause__ is error

    def test_failure_load_file_analysis_context(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        error = create_resolve_error()
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Failure(error),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Failure)
        failure = result.failure()
        assert isinstance(failure, GyomuTestError)
        assert failure.__cause__ is error

    def test_success_multiple_source_files(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (
                    ProjectRelativePath(Path("src/my_package/user.py")),
                    ProjectRelativePath(Path("src/my_package/order.py")),
                )
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )

        user_analysis = create_file_analysis_context(
            analysis=create_module_analysis(
                symbols=(
                    create_function_analysis(
                        name="create_user",
                        identity=simple_create_declaration_identity(
                            "my_package.user::create_user"
                        ),
                    ),
                )
            )
        )
        order_analysis = create_file_analysis_context(
            analysis=create_module_analysis(
                symbols=(
                    create_function_analysis(
                        name="create_order",
                        identity=simple_create_declaration_identity(
                            "my_package.order::create_order"
                        ),
                    ),
                )
            )
        )

        def load_analysis_side_effect(
            context: ProjectContext,
            file_path: ProjectRelativePath,
            file_hash: str | None = None,
            option: AnalysisOption | None = None,
        ) -> Result[FileAnalysisContext, AnalysisError]:
            if file_path == ProjectRelativePath(Path("src/my_package/user.py")):
                return Success(user_analysis)
            if file_path == ProjectRelativePath(Path("src/my_package/order.py")):
                return Success(order_analysis)

            raise AssertionError(f"Unexpected file path: {file_path}")

        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            side_effect=load_analysis_side_effect,
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 2

        inventories_by_path = {
            inventory.source_file_path: inventory for inventory in inventories
        }

        user_path = ProjectRelativePath(Path("src/my_package/user.py"))
        order_path = ProjectRelativePath(Path("src/my_package/order.py"))

        assert user_path in inventories_by_path
        assert order_path in inventories_by_path

        user_inventory = inventories_by_path[user_path]
        assert len(user_inventory.items) == 1
        assert user_inventory.items[
            0
        ].target_symbol.identity == simple_create_declaration_identity(
            "my_package.user::create_user"
        )

        order_inventory = inventories_by_path[order_path]
        assert len(order_inventory.items) == 1
        assert order_inventory.items[
            0
        ].target_symbol.identity == simple_create_declaration_identity(
            "my_package.order::create_order"
        )

    def test_return_empty_when_no_symbols(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/empty.py")),)
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=())
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        assert result.unwrap() == ()

    def test_return_empty_when_no_included_files(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        mock_load = mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context"
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        assert result.unwrap() == ()
        mock_load.assert_not_called()

    def test_ignore_inner_class(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        outer_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            inner_classes=(
                create_inner_class_analysis(
                    name="Inner",
                    identity=simple_create_declaration_identity(
                        "my_package.user::User.Inner"
                    ),
                ),
            ),
        )
        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(outer_class,))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        assert result.unwrap() == ()

    def test_success_class_with_method_and_inner_class(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        target_method = create_method_analysis(
            name="validate",
            identity=simple_create_declaration_identity(
                "my_package.user::User.validate"
            ),
        )
        outer_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(target_method,),
            inner_classes=(
                create_inner_class_analysis(
                    name="Inner",
                    identity=simple_create_declaration_identity(
                        "my_package.user::User.Inner"
                    ),
                    methods=(
                        create_method_analysis(
                            name="run",
                            identity=simple_create_declaration_identity(
                                "my_package.user::User.Inner.run"
                            ),
                        ),
                    ),
                ),
            ),
        )
        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(outer_class,))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 1
        assert inventory.items[0].target_symbol == target_method

    def test_empty_without_in_scope_symbol(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(
                        symbols=(
                            create_variable_analysis(
                                name="validate",
                                identity=simple_create_declaration_identity(
                                    "my_package.user::validate"
                                ),
                            ),
                        )
                    )
                )
            ),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 0

    def test_success_simple_function_with_multiple_test_file_paths(
        self,
        mocker: MockerFixture,
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        target_function = create_function_analysis(
            name="validate",
            identity=simple_create_declaration_identity("my_package.user::validate"),
        )
        first_test_path = ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        second_test_path = ProjectRelativePath(
            Path("tests/integration/my_package/test_user_integration.py")
        )

        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(symbols=(target_function,))
                )
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected._build_test_file_paths",
            return_value=((first_test_path, "unit"), (second_test_path, "integration")),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 1

        source_item = inventory.items[0]
        assert source_item.target_symbol == target_function
        assert len(source_item.test_items) == 2

        assert tuple(item.test_file_path for item in source_item.test_items) == (
            first_test_path,
            second_test_path,
        )

    def test_success_class_with_multiple_methods_and_test_file_paths(
        self,
        mocker: MockerFixture,
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )

        first_method = create_method_analysis(
            name="validate",
            identity=create_declaration_identity(
                symbol_id=SymbolId("my_package.user::User"),
                declaration_id=DeclarationId(".::validate"),
            ),
        )
        second_method = create_method_analysis(
            name="normalize",
            identity=create_declaration_identity(
                symbol_id=SymbolId("my_package.user::User"),
                declaration_id=DeclarationId(".::normalize"),
            ),
        )
        target_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(first_method, second_method),
        )

        first_test_path = ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        second_test_path = ProjectRelativePath(
            Path("tests/integration/my_package/test_user_integration.py")
        )

        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(symbols=(target_class,))
                )
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected._build_test_file_paths",
            return_value=((first_test_path, "unit"), (second_test_path, "integration")),
        )

        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_pydantic_basemodel",
            return_value=Success(False),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 2

        items_by_identity = {
            item.target_symbol.identity: item for item in inventory.items
        }

        first_method_item = items_by_identity[first_method.identity]
        second_method_item = items_by_identity[second_method.identity]

        assert len(first_method_item.test_items) == 2
        assert tuple(item.test_file_path for item in first_method_item.test_items) == (
            first_test_path,
            second_test_path,
        )

        assert len(second_method_item.test_items) == 2
        assert tuple(item.test_file_path for item in second_method_item.test_items) == (
            first_test_path,
            second_test_path,
        )

    def test_ignore_variable_when_function_exists(
        self,
        mocker: MockerFixture,
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        function = create_function_analysis()
        variable = create_variable_analysis()

        file_analysis = create_module_analysis(
            symbols=(function, variable),
        )

        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(create_file_analysis_context(analysis=file_analysis)),
        )
        mocker.patch(
            "gyomu_test.inventory.expected._build_test_file_paths",
            return_value=(
                (ProjectRelativePath(Path("tests/unit/test_user.py")), "unit"),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected._build_test_item",
            return_value=create_test_item(),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1
        assert inventories[0].source_file_path == source_file_path
        assert len(inventories[0].items) == 1
        assert inventories[0].items[0].target_symbol is function

    def test_success_exclude_protocol_model(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        target_method = create_method_analysis(
            name="validate",
            identity=create_declaration_identity(
                symbol_id=SymbolId("my_package.user::User"),
                declaration_id=DeclarationId(".::validate"),
            ),
        )
        target_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(target_method,),
        )
        first_test_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        second_test_path = ProjectRelativePath(
            Path("tests/integration/test_user_integration.py")
        )

        mocker.patch(
            "gyomu_test.inventory.expected._build_test_file_paths",
            return_value=((first_test_path, "unit"), (second_test_path, "integration")),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(symbols=(target_class,))
                ),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_protocol",
            return_value=Success(True),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 0

    def test_failure_inherits_from_protocol(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(
                    analysis=create_module_analysis(
                        symbols=(
                            create_class_analysis(
                                name="User",
                                identity=simple_create_declaration_identity(
                                    "my_package.user::User"
                                ),
                            ),
                        )
                    )
                ),
            ),
        )
        error = create_resolve_error()
        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_protocol",
            return_value=Failure(error),
        )

        result = collect_source_inventory(
            project_context=project_context,
            workspace_context=workspace_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Failure)
        failure = result.failure()
        assert isinstance(failure, GyomuTestError)
        assert failure.__cause__ is error

    def test_success_variable_with_type(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        variable = create_variable_analysis(
            name="LLM_CONTEXT_SECTION_PROMPT_MAP", type=create_type_analysis()
        )
        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(variable,))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 1
        assert inventory.items[0].target_symbol == variable

    def test_success_empty_with_typed_private_variable(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        variable = create_variable_analysis(
            name="_LLM_CONTEXT_SECTION_PROMPT_MAP",
            type=create_type_analysis(),
            visibility=Visibility.PRIVATE,
        )
        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(variable,))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 0

    def test_success_empty_with_untyped_variable(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        variable = create_variable_analysis(name="LLM_CONTEXT_SECTION_PROMPT_MAP")
        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(variable,))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 0

    def test_success_typealias_with_type(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        typealias = create_type_alias_analysis(
            name="SymbolAnalysis", alias_type=create_type_analysis()
        )
        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(typealias,))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 1
        assert inventory.items[0].target_symbol == typealias

    def test_success_empty_with_typed_private_typealias(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        typealias = create_type_alias_analysis(
            name="_SymbolAnalysis",
            alias_type=create_type_analysis(),
            visibility=Visibility.PRIVATE,
        )

        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(typealias,))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 0

    def test_success_empty_with_untyped_typealias(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
            ),
            package_roots=(
                create_package_root(
                    module_name="my_package",
                    path=ProjectRelativePath(Path("src/my_package")),
                ),
            ),
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )

        typealias = create_type_alias_analysis(name="SymbolAnalysis")
        file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(typealias,))
        )
        mocker.patch(
            "gyomu_test.inventory.expected.load_file_analysis_context",
            return_value=Success(file_analysis),
        )

        result = collect_source_inventory(
            project_context, workspace_context, source_file_mappings=None
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 0
