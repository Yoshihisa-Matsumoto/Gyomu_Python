from pathlib import Path

from gyomu_python_analysis.project.context import ProjectContext
from gyomu_schema.schemas.python.types import ProjectRelativePath, SourceRelativePath
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestCase,
    TestFunctionItem,
    TestItem,
)
from gyomu_schema.schemas.types import FullPath
from gyomu_test.error.inventory import FileInventoryError, ProjectInventoryError
from gyomu_test.error.test import GyomuTestError
from gyomu_test.inventory.existing import (
    _find_source_target,
    _find_target_config,
    _get_expected_source_file,
    _get_expected_source_file_path,
    _get_test_kind,
    _to_snake_case,
    collect_existing_test_inventory,
)
from pytest import fixture
from pytest_mock import MockerFixture
from returns.result import Failure, Result, Success

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_package_root,
    create_workspace_root,
)
from packages.schema.test_support.config_helpers import (
    create_source_file_mapping,
    create_source_file_mappings,
    create_test_file_mapping,
)
from packages.schema.test_support.python_helpers import (
    create_class_analysis,
    create_file_analysis_context,
    create_function_analysis,
    create_method_analysis,
    create_module_analysis,
    create_type_alias_analysis,
    create_variable_analysis,
    simple_create_declaration_identity,
)
from packages.test.test_support.helpers import create_file_inventory_error


class TestFindTargetConfig:
    @fixture
    def project_context(self) -> ProjectContext:
        return build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )

    def test_returns_matching_source_file_mapping(
        self, project_context: ProjectContext
    ) -> None:
        source_file_mapping = create_source_file_mapping(
            source_file_path=SourceRelativePath(Path("package/module/user.py")),
            test_files_by_mode={
                "unit": (
                    create_test_file_mapping(
                        file=Path("test_user.py"),
                    ),
                ),
            },
        )
        source_file_mapping_config = create_source_file_mappings(
            mappings=(source_file_mapping,),
        )
        project_context = build_project_context()
        result = _find_target_config(
            test_file_path=ProjectRelativePath(Path("tests/unit/module/test_user.py")),
            source_file_mapping_config=source_file_mapping_config,
            test_kind="unit",
            project_context=project_context,
        )

        assert result == source_file_mapping

    def test_returns_matching_integration_mapping(
        self, project_context: ProjectContext
    ) -> None:
        source_file_mapping = create_source_file_mapping(
            source_file_path=SourceRelativePath(Path("package/module/user.py")),
            test_files_by_mode={
                "unit": (
                    create_test_file_mapping(
                        file=Path("test_user.py"),
                    ),
                ),
                "integration": (
                    create_test_file_mapping(
                        file=Path("test_user_integration.py"),
                    ),
                ),
            },
        )
        source_file_mapping_config = create_source_file_mappings(
            mappings=(source_file_mapping,),
        )

        result = _find_target_config(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/module/test_user_integration.py")
            ),
            source_file_mapping_config=source_file_mapping_config,
            test_kind="integration",
            project_context=project_context,
        )

        assert result == source_file_mapping

    def test_returns_none_when_config_is_none(
        self, project_context: ProjectContext
    ) -> None:
        result = _find_target_config(
            test_file_path=ProjectRelativePath(Path("tests/unit/module/test_user.py")),
            source_file_mapping_config=None,
            test_kind="unit",
            project_context=project_context,
        )

        assert result is None

    def test_returns_none_when_test_kind_is_out_of_scope(
        self, project_context: ProjectContext
    ) -> None:
        source_file_mapping = create_source_file_mapping(
            source_file_path=SourceRelativePath(Path("package/module/user.py")),
            test_files_by_mode={
                "unit": (
                    create_test_file_mapping(
                        file=Path("test_user.py"),
                    ),
                ),
                "integration": (
                    create_test_file_mapping(
                        file=Path("test_user_integration.py"),
                    ),
                ),
            },
        )
        source_file_mapping_config = create_source_file_mappings(
            mappings=(source_file_mapping,),
        )

        result = _find_target_config(
            test_file_path=ProjectRelativePath(Path("tests/unit/module/test_user.py")),
            source_file_mapping_config=source_file_mapping_config,
            test_kind="out-of-scope",
            project_context=project_context,
        )

        assert result is None

    def test_returns_none_when_test_file_path_does_not_match(
        self, project_context: ProjectContext
    ) -> None:
        source_file_mapping = create_source_file_mapping(
            source_file_path=SourceRelativePath(Path("package/module/user.py")),
            test_files_by_mode={
                "unit": (
                    create_test_file_mapping(
                        file=Path("test_user.py"),
                    ),
                ),
            },
        )
        source_file_mapping_config = create_source_file_mappings(
            mappings=(source_file_mapping,),
        )

        result = _find_target_config(
            test_file_path=ProjectRelativePath(
                Path("tests/unit/package/module/test_other.py")
            ),
            source_file_mapping_config=source_file_mapping_config,
            test_kind="unit",
            project_context=project_context,
        )

        assert result is None

    def test_returns_none_when_test_kind_is_not_configured(
        self, project_context: ProjectContext
    ) -> None:
        source_file_mapping = create_source_file_mapping(
            source_file_path=SourceRelativePath(Path("package/module/user.py")),
            test_files_by_mode={
                "unit": (
                    create_test_file_mapping(
                        file=Path("test_user.py"),
                    ),
                ),
            },
        )
        source_file_mapping_config = create_source_file_mappings(
            mappings=(source_file_mapping,),
        )

        result = _find_target_config(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/package/module/test_user_integration.py")
            ),
            source_file_mapping_config=source_file_mapping_config,
            test_kind="integration",
            project_context=project_context,
        )

        assert result is None

    def test_returns_matching_source_file_mapping_when_second_file_matches(
        self, project_context: ProjectContext
    ) -> None:
        source_file_mapping = create_source_file_mapping(
            source_file_path=SourceRelativePath(Path("package/module/user.py")),
            test_files_by_mode={
                "unit": (
                    create_test_file_mapping(
                        file=Path("test_user.py"),
                    ),
                    create_test_file_mapping(
                        file=Path("test_user_service.py"),
                    ),
                ),
            },
        )
        source_file_mapping_config = create_source_file_mappings(
            mappings=(source_file_mapping,),
        )

        result = _find_target_config(
            test_file_path=ProjectRelativePath(
                Path("tests/unit/module/test_user_service.py")
            ),
            source_file_mapping_config=source_file_mapping_config,
            test_kind="unit",
            project_context=project_context,
        )

        assert result == source_file_mapping

    def test_returns_matching_mapping_when_multiple_source_mappings_exist(
        self, project_context: ProjectContext
    ) -> None:
        first_mapping = create_source_file_mapping(
            source_file_path=SourceRelativePath(Path("package/module/other.py")),
            test_files_by_mode={
                "unit": (
                    create_test_file_mapping(
                        file=Path("test_other.py"),
                    ),
                ),
            },
        )
        matching_mapping = create_source_file_mapping(
            source_file_path=SourceRelativePath(Path("package/module/user.py")),
            test_files_by_mode={
                "unit": (
                    create_test_file_mapping(
                        file=Path("test_user.py"),
                    ),
                ),
            },
        )
        source_file_mapping_config = create_source_file_mappings(
            mappings=(first_mapping, matching_mapping),
        )

        result = _find_target_config(
            test_file_path=ProjectRelativePath(Path("tests/unit/module/test_user.py")),
            source_file_mapping_config=source_file_mapping_config,
            test_kind="unit",
            project_context=project_context,
        )

        assert result == matching_mapping


def resolve_source_file_path(
    *,
    test_file_path: ProjectRelativePath,
    target_paths: tuple[SourceRelativePath, ...],
    project_context: ProjectContext,
) -> Result[SourceRelativePath, FileInventoryError]:
    assert target_paths
    return Success(target_paths[0])


class TestGetExpectedSourceFilePath:
    @fixture
    def project_context(self) -> ProjectContext:
        return build_project_context(
            package_roots=(create_package_root(module_name="package"),)
        )

    def test_success(self, mocker: MockerFixture) -> None:
        project_context = build_project_context()
        mocker.patch(
            "gyomu_test.inventory.existing._resolve_source_file_path",
            side_effect=resolve_source_file_path,
        )
        result = _get_expected_source_file_path(
            test_file_path=ProjectRelativePath(Path("tests/unit/module/test_user.py")),
            test_kind="unit",
            source_file_mapping_config=None,
            project_context=project_context,
        )

        assert isinstance(result, Success)
        assert result.unwrap() == SourceRelativePath(Path("package/module/user.py"))

    def test_fail_with_non_tests_folder(self) -> None:
        project_context = build_project_context()
        result = _get_expected_source_file_path(
            test_file_path=ProjectRelativePath(
                Path("non_support/unit/module/test_user.py")
            ),
            test_kind="unit",
            source_file_mapping_config=None,
            project_context=project_context,
        )

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), FileInventoryError)

    def test_fail_with_insufficient_path_parts(self) -> None:
        project_context = build_project_context()

        result = _get_expected_source_file_path(
            test_file_path=ProjectRelativePath(Path("tests/test_user.py")),
            test_kind="out-of-scope",
            source_file_mapping_config=None,
            project_context=project_context,
        )

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), FileInventoryError)

    def test_fail_with_invalid_test_file_name(
        self, project_context: ProjectContext
    ) -> None:

        result = _get_expected_source_file_path(
            test_file_path=ProjectRelativePath(
                Path("tests/unit/package/module/user.py")
            ),
            test_kind="unit",
            source_file_mapping_config=None,
            project_context=project_context,
        )

        assert isinstance(result, Failure)
        assert isinstance(result.failure(), FileInventoryError)

    def test_success_with_source_file_mapping(
        self, project_context: ProjectContext
    ) -> None:
        source_file_path = SourceRelativePath(Path("package/module/user.py"))
        source_file_mapping_config = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=source_file_path,
                    test_files_by_mode={
                        "unit": (
                            create_test_file_mapping(
                                file=Path("test_user_custom.py"),
                            ),
                        ),
                    },
                ),
            ),
        )

        result = _get_expected_source_file_path(
            test_file_path=ProjectRelativePath(
                Path("tests/unit/module/test_user_custom.py")
            ),
            test_kind="unit",
            source_file_mapping_config=source_file_mapping_config,
            project_context=project_context,
        )

        assert isinstance(result, Success)
        assert result.unwrap() == source_file_path

    def test_success_with_integration_source_file_mapping(
        self, project_context: ProjectContext
    ) -> None:
        source_file_path = SourceRelativePath(Path("package/module/model_execution.py"))
        source_file_mapping_config = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=source_file_path,
                    test_files_by_mode={
                        "integration": (
                            create_test_file_mapping(
                                file=Path("test_generate_object.py"),
                            ),
                        ),
                    },
                ),
            ),
        )

        result = _get_expected_source_file_path(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/module/test_generate_object.py")
            ),
            test_kind="integration",
            source_file_mapping_config=source_file_mapping_config,
            project_context=project_context,
        )

        assert isinstance(result, Success)
        assert result.unwrap() == source_file_path

    def test_success_falls_back_when_no_mapping_matches(
        self, mocker: MockerFixture
    ) -> None:
        source_file_mapping_config = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(
                        Path("package/module/model_execution.py")
                    ),
                    test_files_by_mode={
                        "unit": (
                            create_test_file_mapping(
                                file=Path("test_model_execution.py"),
                            ),
                        ),
                    },
                ),
            ),
        )
        project_context = build_project_context()
        mocker.patch(
            "gyomu_test.inventory.existing._resolve_source_file_path",
            side_effect=resolve_source_file_path,
        )
        result = _get_expected_source_file_path(
            test_file_path=ProjectRelativePath(Path("tests/unit/module/test_user.py")),
            test_kind="unit",
            source_file_mapping_config=source_file_mapping_config,
            project_context=project_context,
        )

        assert isinstance(result, Success)
        assert result.unwrap() == SourceRelativePath(Path("package/module/user.py"))


class TestGetTestKind:
    def test_unit(self) -> None:
        result = _get_test_kind(
            test_file_path=ProjectRelativePath(Path("tests/unit/module/test_user.py"))
        )

        assert result == "unit"

    def test_integration(self) -> None:
        result = _get_test_kind(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/package/module/test_user.py")
            )
        )

        assert result == "integration"

    def test_out_of_scope_for_unknown_kind(self) -> None:
        result = _get_test_kind(
            test_file_path=ProjectRelativePath(
                Path("tests/functional/package/module/test_user.py")
            )
        )

        assert result == "out-of-scope"

    def test_none_for_non_tests_folder(self) -> None:
        result = _get_test_kind(
            test_file_path=ProjectRelativePath(
                Path("other/unit/package/module/test_user.py")
            )
        )

        assert result is None

    def test_none_for_insufficient_path_parts(self) -> None:
        result = _get_test_kind(test_file_path=ProjectRelativePath(Path("tests")))

        assert result is None


class TestToSnakeCase:
    def test_success(self) -> None:
        result = _to_snake_case("CompileAttach")

        assert result == "compile_attach"

    def test_success_with_snake_case(self) -> None:
        result = _to_snake_case("compile_attach")

        assert result == "compile_attach"

    def test_success_with_empty_string(self) -> None:
        result = _to_snake_case("")

        assert result == ""


class TestFindSourceTarget:
    def test_find_class(self) -> None:
        source_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_class

    def test_find_method(self) -> None:
        source_method = create_method_analysis(
            name="validate",
            identity=simple_create_declaration_identity(
                "my_package.user::User.validate"
            ),
        )
        source_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(source_method,),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="TestUser_Validate",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser_Validate"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_method

    def test_find_function(self) -> None:
        source_function = create_function_analysis(
            name="compile_attach",
            identity=simple_create_declaration_identity(
                "my_package.user::compile_attach"
            ),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_function,))
        )
        test_class = create_class_analysis(
            name="TestCompileAttach",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestCompileAttach"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_function

    def test_return_none_when_source_target_not_found(self) -> None:
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=())
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is None

    def test_return_none_when_class_name_does_not_start_with_test(self) -> None:
        source_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::User"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is None

    def test_return_none_when_class_name_has_too_many_parts(self) -> None:
        source_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="TestUser_Validate_Extra",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser_Validate_Extra"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is None

    def test_return_none_when_method_not_found(self) -> None:
        source_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="TestUser_Validate",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser_Validate"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is None

    def test_find_private_function(self) -> None:
        source_function = create_function_analysis(
            name="_compile_attach",
            identity=simple_create_declaration_identity(
                "my_package.attach::_compile_attach"
            ),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_function,))
        )
        test_class = create_class_analysis(
            name="TestCompileAttach",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_attach::TestCompileAttach"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_function

    def test_find_function_when_class_not_found(self) -> None:
        source_function = create_function_analysis(
            name="compile_attach",
            identity=simple_create_declaration_identity(
                "my_package.attach::compile_attach"
            ),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_function,))
        )
        test_class = create_class_analysis(
            name="TestCompileAttach",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_attach::TestCompileAttach"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_function

    def test_find_private_class(self) -> None:
        source_class = create_class_analysis(
            name="_User",
            identity=simple_create_declaration_identity("my_package.user::_User"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_class

    def test_find_method_of_private_class(self) -> None:
        source_method = create_method_analysis(
            name="validate",
            identity=simple_create_declaration_identity(
                "my_package.user::_User.validate"
            ),
        )
        source_class = create_class_analysis(
            name="_User",
            identity=simple_create_declaration_identity("my_package.user::_User"),
            methods=(source_method,),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="TestUser_Validate",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser_Validate"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_method

    def test_find_private_method(self) -> None:
        source_method = create_method_analysis(
            name="_validate",
            identity=simple_create_declaration_identity(
                "my_package.user::User._validate"
            ),
        )
        source_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(source_method,),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="TestUser_Validate",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser_Validate"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_method

    def test_find_private_method_of_private_class(self) -> None:
        source_method = create_method_analysis(
            name="_validate",
            identity=simple_create_declaration_identity(
                "my_package.user::_User._validate"
            ),
        )
        source_class = create_class_analysis(
            name="_User",
            identity=simple_create_declaration_identity("my_package.user::_User"),
            methods=(source_method,),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )
        test_class = create_class_analysis(
            name="TestUser_Validate",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser_Validate"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_method

    def test_return_none_when_function_not_found(self) -> None:
        source_function = create_function_analysis(
            name="other_function",
            identity=simple_create_declaration_identity(
                "my_package.user::other_function"
            ),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_function,))
        )
        test_class = create_class_analysis(
            name="TestCompileAttach",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestCompileAttach"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is None

    def test_find_class_before_function(self) -> None:
        source_class = create_class_analysis(
            name="CompileAttach",
            identity=simple_create_declaration_identity(
                "my_package.attach::CompileAttach"
            ),
        )
        source_function = create_function_analysis(
            name="compile_attach",
            identity=simple_create_declaration_identity(
                "my_package.attach::compile_attach"
            ),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class, source_function))
        )
        test_class = create_class_analysis(
            name="TestCompileAttach",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_attach::TestCompileAttach"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_class

    def test_ignore_non_class_symbol_with_matching_name(self) -> None:
        source_function = create_function_analysis(
            name="CompileAttach",
            identity=simple_create_declaration_identity(
                "my_package.attach::CompileAttach"
            ),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_function,))
        )
        test_class = create_class_analysis(
            name="TestCompileAttach",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_attach::TestCompileAttach"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is None

    def test_prefers_class_without_leading_underscore(self) -> None:
        # Arrange
        # 同一ファイル内に User と _User が存在する状況を作る。
        # 既存テストの FileAnalysisContext / ClassAnalysis の生成方法に合わせる。
        source_class = create_class_analysis(
            name="_User",
            identity=simple_create_declaration_identity("my_package.user::_User"),
            methods=(),
        )
        public_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class, public_class))
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )
        # Act
        result = _find_source_target(test_class, source_file_analysis)

        # Assert
        assert result is public_class

    def test_type_alias(self) -> None:
        source_type_alias = create_type_alias_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_type_alias,))
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_type_alias

    def test_prefer_function_rather_than_type_alias(self) -> None:
        source_type_alias = create_type_alias_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
        )
        source_function = create_function_analysis(
            name="user",
            identity=simple_create_declaration_identity("my_package.user::user"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(
                symbols=(source_type_alias, source_function)
            )
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_function

    def test_variable(self) -> None:
        source_variable = create_variable_analysis(
            name="USER",
            identity=simple_create_declaration_identity("my_package.user::USER"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_variable,))
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_variable

    def test_variable_with_underscore(self) -> None:
        source_variable = create_variable_analysis(
            name="SUPER_USER",
            identity=simple_create_declaration_identity("my_package.user::SUPER_USER"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_variable,))
        )
        test_class = create_class_analysis(
            name="TestSuperUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestSuperUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_variable

    def test_prefer_function_rather_than_variable(self) -> None:
        source_variable = create_variable_analysis(
            name="USER",
            identity=simple_create_declaration_identity("my_package.user::USER"),
        )
        source_function = create_function_analysis(
            name="user",
            identity=simple_create_declaration_identity("my_package.user::user"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_variable, source_function))
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_function

    def test_prefer_typealias_rather_than_variable(self) -> None:
        source_variable = create_variable_analysis(
            name="USER",
            identity=simple_create_declaration_identity("my_package.user::USER"),
        )
        source_type_alias = create_type_alias_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(
                symbols=(source_variable, source_type_alias)
            )
        )
        test_class = create_class_analysis(
            name="TestUser",
            identity=simple_create_declaration_identity(
                "tests.unit.package.module.test_user::TestUser"
            ),
        )

        result = _find_source_target(
            test_class=test_class,
            source_file_analysis=source_file_analysis,
        )

        assert result is source_type_alias


class TestGetExpectedSourceFile:
    def test_success_when_source_file_does_not_exist(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        test_file_path = ProjectRelativePath(Path("tests/unit/module/test_user.py"))

        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file_path",
            return_value=Success(SourceRelativePath(Path("package/module/user.py"))),
        )
        mocker.patch("gyomu_test.inventory.existing.load_file_analysis_context")

        result = _get_expected_source_file(
            project_context=project_context,
            test_file_path=test_file_path,
            source_file_mapping_config=None,
        )

        assert result == Success(
            (
                ProjectRelativePath(Path("src/package/module/user.py")),
                "unit",
                None,
            )
        )

    def test_success_when_source_file_does_not_really_exist(
        self,
        tmp_path: Path,
        mocker: MockerFixture,
    ) -> None:
        project_root = FullPath(tmp_path)
        test_file_path = ProjectRelativePath(Path("tests/unit/module/test_user.py"))
        expected_source_file_path = SourceRelativePath(Path("package/module/user.py"))

        test_file = project_root / test_file_path
        test_file.parent.mkdir(parents=True)
        test_file.touch()

        project_context = build_project_context(
            project_root=project_root,
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )

        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file_path",
            return_value=Success(expected_source_file_path),
        )
        load_file_analysis_context = mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context"
        )

        result = _get_expected_source_file(
            project_context=project_context,
            test_file_path=test_file_path,
            source_file_mapping_config=None,
        )

        assert result == Success(
            (project_context.source_root / expected_source_file_path, "unit", None)
        )
        load_file_analysis_context.assert_not_called()

    def test_success_when_source_file_exists(
        self,
        mocker: MockerFixture,
    ) -> None:
        test_file_path = ProjectRelativePath(Path("tests/unit/module/test_user.py"))
        expected_source_file_path = SourceRelativePath(Path("package/module/user.py"))
        test_kind = "unit"
        source_file_analysis = create_file_analysis_context()

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src") / expected_source_file_path),)
            ),
        )

        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file_path",
            return_value=Success(expected_source_file_path),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_test_kind",
            return_value=test_kind,
        )
        load_file_analysis_context = mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(source_file_analysis),
        )
        mocker.patch.object(
            Path,
            "exists",
            return_value=True,
        )

        result = _get_expected_source_file(
            project_context=project_context,
            test_file_path=test_file_path,
            source_file_mapping_config=None,
        )

        assert result == Success(
            (
                project_context.source_root / expected_source_file_path,
                test_kind,
                source_file_analysis,
            )
        )
        load_file_analysis_context.assert_called_once_with(
            context=project_context,
            file_path=project_context.source_root / expected_source_file_path,
        )

    def test_failure_when_test_kind_is_unknown(
        self,
        mocker: MockerFixture,
    ) -> None:
        test_file_path = ProjectRelativePath(
            Path("tests/unknown/package/module/test_user.py")
        )
        expected_source_file_path = SourceRelativePath(Path("package/module/user.py"))

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src")) / expected_source_file_path,)
            ),
        )

        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file_path",
            return_value=Success(expected_source_file_path),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_test_kind",
            return_value=None,
        )
        load_file_analysis_context = mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
        )
        mocker.patch.object(Path, "exists", return_value=True)

        result = _get_expected_source_file(
            project_context=project_context,
            test_file_path=test_file_path,
            source_file_mapping_config=None,
        )

        assert result == Failure(
            FileInventoryError(
                project_relative_path=test_file_path,
                missing_annotations=(),
                reference_errors=(),
                invalid_reason="invalid_test_path",
            )
        )
        load_file_analysis_context.assert_not_called()

    def test_failure_when_source_file_analysis_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        test_file_path = ProjectRelativePath(Path("tests/unit/module/test_user.py"))
        expected_source_file_path = SourceRelativePath(Path("package/module/user.py"))
        expected_source_file_projectpath = (
            ProjectRelativePath(Path("src")) / expected_source_file_path
        )
        source_file_error = FileInventoryError(
            project_relative_path=expected_source_file_projectpath,
            missing_annotations=(),
            reference_errors=(),
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset((expected_source_file_projectpath,)),
        )

        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file_path",
            return_value=Success(expected_source_file_path),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_test_kind",
            return_value="unit",
        )
        mocker.patch.object(Path, "exists", return_value=True)
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Failure(source_file_error),
        )

        result = _get_expected_source_file(
            project_context=project_context,
            test_file_path=test_file_path,
            source_file_mapping_config=None,
        )

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, GyomuTestError)
        assert str(error).startswith("fail to analyze source file")
        assert error.__cause__ is source_file_error

    def test_failure_when_expected_source_file_path_cannot_be_resolved(
        self,
        mocker: MockerFixture,
    ) -> None:
        test_file_path = ProjectRelativePath(Path("tests/unit/module/test_user.py"))
        error = GyomuTestError("Invalid test file path")

        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file_path",
            return_value=Failure(error),
        )
        get_test_kind = mocker.patch(
            "gyomu_test.inventory.existing._get_test_kind",
        )
        load_file_analysis_context = mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
        )

        result = _get_expected_source_file(
            project_context=build_project_context(
                project_root=FullPath(Path("/tmp/packages/project")),
                source_root=ProjectRelativePath(Path("src")),
                included_files=frozenset(),
            ),
            test_file_path=test_file_path,
            source_file_mapping_config=None,
        )

        assert result == Failure(error)
        get_test_kind.assert_called_once_with(test_file_path=test_file_path)
        load_file_analysis_context.assert_not_called()


class TestCollectExistingTestInventory:
    def test_success_when_no_test_files(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(),
        )
        load_file_analysis_context = mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
        )
        get_expected_source_file = mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=create_source_file_mappings(),
        )

        assert result == Success(())
        load_file_analysis_context.assert_not_called()
        get_expected_source_file.assert_not_called()

    def test_failure_when_test_file_analysis_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        source_error = FileInventoryError(
            project_relative_path=ProjectRelativePath(Path("tests/unit/test_user.py")),
            missing_annotations=(),
            reference_errors=(),
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file,),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Failure(source_error),
        )
        get_expected_source_file = mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=create_source_file_mappings(),
        )

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, GyomuTestError)
        assert str(error).startswith("fail to analyze test file")
        assert error.__cause__ is source_error
        get_expected_source_file.assert_not_called()

    def test_success_when_source_file_does_not_exist(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))
        test_class = create_class_analysis(name="TestUser")
        test_function = create_function_analysis(name="test_standalone")

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class, test_function))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file,),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success((expected_source_file_path, "unit", None)),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(),
                    unknown_items=(
                        TestItem(
                            test_file_path=test_file_path,
                            test_kind="unit",
                            test_class_identity=test_class.identity,
                            test_cases=(),
                        ),
                    ),
                    unknown_cases=(
                        TestFunctionItem(
                            test_file_path=test_file_path,
                            test_kind="unit",
                            test_case=TestCase(
                                test_case_identity=test_function.identity
                            ),
                        ),
                    ),
                ),
            )
        )

    def test_success_when_source_file_exist(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))
        test_class = create_class_analysis(name="TestUser")
        test_function = create_function_analysis(name="test_standalone")

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class, test_function))
        )
        source_class = create_class_analysis(name="User")
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file,),
        )
        load_file_analysis_context_mock = mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(
                        SourceInventoryItem(
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path,
                                    test_kind="unit",
                                    test_class_identity=test_class.identity,
                                    test_cases=(),
                                ),
                            ),
                            target_symbol=source_class,
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(
                        TestFunctionItem(
                            test_file_path=test_file_path,
                            test_kind="unit",
                            test_case=TestCase(
                                test_case_identity=test_function.identity
                            ),
                        ),
                    ),
                ),
            )
        )
        load_file_analysis_context_mock.assert_called_once_with(
            context=project_root_context,
            file_path=ProjectRelativePath(
                test_file.relative_to(project_root_context.project_root)
            ),
        )

    def test_success_when_source_target_does_not_exist(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))
        test_class = create_class_analysis(name="TestUser")
        test_function = create_function_analysis(name="test_standalone")

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class, test_function))
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=())
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file,),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(),
                    unknown_items=(
                        TestItem(
                            test_file_path=test_file_path,
                            test_kind="unit",
                            test_class_identity=test_class.identity,
                            test_cases=(),
                        ),
                    ),
                    unknown_cases=(
                        TestFunctionItem(
                            test_file_path=test_file_path,
                            test_kind="unit",
                            test_case=TestCase(
                                test_case_identity=test_function.identity
                            ),
                        ),
                    ),
                ),
            )
        )

    def test_success_when_source_method_exist(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))
        test_class_method = create_method_analysis(name="test_success")
        test_class = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_class_method,),
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class,))
        )
        source_method = create_method_analysis(name="get_name")
        source_class = create_class_analysis(name="User", methods=(source_method,))
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file,),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(
                        SourceInventoryItem(
                            target_symbol=source_method,
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path,
                                    test_kind="unit",
                                    test_class_identity=test_class.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_class_method.identity
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            )
        )

    def test_success_when_source_method_does_not_exist(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))
        test_class_method = create_method_analysis(name="test_success")
        test_class = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_class_method,),
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class,))
        )
        source_class = create_class_analysis(name="User", methods=())
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file,),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(),
                    unknown_items=(
                        TestItem(
                            test_file_path=test_file_path,
                            test_kind="unit",
                            test_class_identity=test_class.identity,
                            test_cases=(
                                TestCase(test_case_identity=test_class_method.identity),
                            ),
                        ),
                    ),
                    unknown_cases=(),
                ),
            )
        )

    def test_success_when_source_method_exist_and_multiple_test_methods_exist(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))
        test_class_method = create_method_analysis(name="test_success")
        test_class_method_fail = create_method_analysis(name="test_fail")
        test_class = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_class_method, test_class_method_fail),
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class,))
        )
        source_method = create_method_analysis(name="get_name")
        source_class = create_class_analysis(name="User", methods=(source_method,))
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file,),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(
                        SourceInventoryItem(
                            target_symbol=source_method,
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path,
                                    test_kind="unit",
                                    test_class_identity=test_class.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_class_method.identity
                                        ),
                                        TestCase(
                                            test_case_identity=test_class_method_fail.identity
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            )
        )

    def test_success_when_source_method_exist_and_non_test_method_exist(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))
        test_class_method = create_method_analysis(name="test_success")
        test_class_method_fail = create_method_analysis(name="test_fail")
        helper_method = create_method_analysis(name="helper_method")
        test_class = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_class_method, test_class_method_fail, helper_method),
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class,))
        )
        source_method = create_method_analysis(name="get_name")
        source_class = create_class_analysis(name="User", methods=(source_method,))
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file,),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(
                        SourceInventoryItem(
                            target_symbol=source_method,
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path,
                                    test_kind="unit",
                                    test_class_identity=test_class.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_class_method.identity
                                        ),
                                        TestCase(
                                            test_case_identity=test_class_method_fail.identity
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            )
        )

    def test_success_when_multiple_test_files_exist(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_order.py"
        )

        test_file_path_1 = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_file_path_2 = ProjectRelativePath(Path("tests/unit/test_order.py"))

        expected_source_file_path_1 = ProjectRelativePath(Path("src/user.py"))
        expected_source_file_path_2 = ProjectRelativePath(Path("src/order.py"))

        test_class_1 = create_class_analysis(name="TestUser_Validate")
        test_class_2 = create_class_analysis(name="TestOrder_Validate")

        source_method_1 = create_method_analysis(
            name="validate",
            identity=simple_create_declaration_identity("test::validate_user"),
        )
        source_class_1 = create_class_analysis(name="User", methods=(source_method_1,))
        source_method_2 = create_method_analysis(
            name="validate",
            identity=simple_create_declaration_identity("test::validate_order"),
        )
        source_class_2 = create_class_analysis(name="Order", methods=(source_method_2,))

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis_1 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class_1,))
        )
        test_file_analysis_2 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class_2,))
        )
        source_file_analysis_1 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class_1,))
        )
        source_file_analysis_2 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class_2,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            side_effect=[
                Success(test_file_analysis_1),
                Success(test_file_analysis_2),
            ],
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            side_effect=[
                Success((expected_source_file_path_1, "unit", source_file_analysis_1)),
                Success((expected_source_file_path_2, "unit", source_file_analysis_2)),
            ],
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path_1,
                    items=(
                        SourceInventoryItem(
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path_1,
                                    test_kind="unit",
                                    test_class_identity=test_class_1.identity,
                                    test_cases=(),
                                ),
                            ),
                            target_symbol=source_method_1,
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(),
                ),
                SourceInventory(
                    source_file_path=expected_source_file_path_2,
                    items=(
                        SourceInventoryItem(
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path_2,
                                    test_kind="unit",
                                    test_class_identity=test_class_2.identity,
                                    test_cases=(),
                                ),
                            ),
                            target_symbol=source_method_2,
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            )
        )

    def test_failure_when_one_of_multiple_test_files_has_invalid_source_path(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_order.py"
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis()
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis()
        )
        source_error = create_file_inventory_error()

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            side_effect=[
                Success(test_file_analysis),
                Success(test_file_analysis),
            ],
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            side_effect=[
                Success(
                    (
                        ProjectRelativePath(Path("src/user.py")),
                        "unit",
                        source_file_analysis,
                    )
                ),
                Failure(source_error),
            ],
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, ProjectInventoryError)
        assert error.message == "invalid test files"
        assert error.project_name == project_context.config.name
        assert error.project_root == project_context.project_root
        assert error.error_files == (source_error,)
        assert error.duplicates == ()

    def test_failure_when_multiple_test_files_have_invalid_source_paths(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_order.py"
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis()
        )
        source_error_1 = create_file_inventory_error()
        source_error_2 = create_file_inventory_error()

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            side_effect=[
                Success(test_file_analysis),
                Success(test_file_analysis),
            ],
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            side_effect=[
                Failure(source_error_1),
                Failure(source_error_2),
            ],
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, ProjectInventoryError)
        assert error.message == "invalid test files"
        assert error.project_name == project_context.config.name
        assert error.project_root == project_context.project_root
        assert error.error_files == (source_error_1, source_error_2)
        assert error.duplicates == ()

    def test_failure_when_one_of_multiple_test_files_fails_analysis(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_order.py"
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis()
        )
        source_error = create_file_inventory_error()

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mock_load_analysis = mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            side_effect=[
                Success(test_file_analysis),
                Failure(source_error),
            ],
        )
        mock_get_expected_source_file = mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (
                    ProjectRelativePath(Path("src/user.py")),
                    "unit",
                    test_file_analysis,
                )
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Failure)
        error = result.failure()
        assert isinstance(error, GyomuTestError)
        assert str(error).startswith("fail to analyze test file")
        assert error.__cause__ is source_error
        assert mock_load_analysis.call_count == 2
        mock_get_expected_source_file.assert_called_once()

    def test_failure_when_expected_source_file_returns_gyomu_test_error(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_order.py"
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis()
        )
        expected_error = GyomuTestError("failed to resolve expected source file")

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        mock_get_expected_source_file = mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Failure(expected_error),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert isinstance(result, Failure)
        assert result.failure() is expected_error
        mock_get_expected_source_file.assert_called_once()

    def test_success_when_multiple_test_files_exist_for_same_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user_extended.py"
        )
        test_file_path_1 = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_file_path_2 = ProjectRelativePath(Path("tests/unit/test_user_extended.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))

        test_method_1 = create_method_analysis(name="test_success")
        test_class_1 = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_method_1,),
        )

        test_method_2 = create_method_analysis(name="test_success_with_empty_name")
        test_class_2 = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_method_2,),
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis_1 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class_1,))
        )
        test_file_analysis_2 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class_2,))
        )

        source_method = create_method_analysis(name="get_name")
        source_class = create_class_analysis(
            name="User",
            methods=(source_method,),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            side_effect=(
                Success(test_file_analysis_1),
                Success(test_file_analysis_2),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(
                        SourceInventoryItem(
                            target_symbol=source_method,
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path_1,
                                    test_kind="unit",
                                    test_class_identity=test_class_1.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_method_1.identity
                                        ),
                                    ),
                                ),
                                TestItem(
                                    test_file_path=test_file_path_2,
                                    test_kind="unit",
                                    test_class_identity=test_class_2.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_method_2.identity
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            )
        )

    def test_success_when_multiple_test_files_exist_for_different_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_account.py"
        )
        test_file_path_1 = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_file_path_2 = ProjectRelativePath(Path("tests/unit/test_account.py"))
        expected_source_file_path_1 = ProjectRelativePath(Path("src/user.py"))
        expected_source_file_path_2 = ProjectRelativePath(Path("src/account.py"))

        test_method_1 = create_method_analysis(name="test_success")
        test_class_1 = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_method_1,),
        )

        test_method_2 = create_method_analysis(name="test_success_with_empty_name")
        test_class_2 = create_class_analysis(
            name="TestAccount_GetName",
            methods=(test_method_2,),
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis_1 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class_1,))
        )
        test_file_analysis_2 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class_2,))
        )

        source_method_1 = create_method_analysis(name="get_name")
        source_class_1 = create_class_analysis(
            name="User",
            methods=(source_method_1,),
        )
        source_file_analysis_1 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class_1,))
        )
        source_method_2 = create_method_analysis(name="get_name")
        source_class_2 = create_class_analysis(
            name="Account",
            methods=(source_method_2,),
        )
        source_file_analysis_2 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class_2,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            side_effect=(
                Success(test_file_analysis_1),
                Success(test_file_analysis_2),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            side_effect=(
                Success((expected_source_file_path_1, "unit", source_file_analysis_1)),
                Success((expected_source_file_path_2, "unit", source_file_analysis_2)),
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path_1,
                    items=(
                        SourceInventoryItem(
                            target_symbol=source_method_1,
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path_1,
                                    test_kind="unit",
                                    test_class_identity=test_class_1.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_method_1.identity
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(),
                ),
                SourceInventory(
                    source_file_path=expected_source_file_path_2,
                    items=(
                        SourceInventoryItem(
                            target_symbol=source_method_2,
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path_2,
                                    test_kind="unit",
                                    test_class_identity=test_class_2.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_method_2.identity
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            )
        )

    def test_success_when_multiple_test_files_exist_with_unknown_item(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user_extended.py"
        )
        test_file_path_1 = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_file_path_2 = ProjectRelativePath(Path("tests/unit/test_user_extended.py"))
        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))

        test_method_1 = create_method_analysis(name="test_success")
        test_class_1 = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_method_1,),
        )

        unknown_test_method = create_method_analysis(name="test_unknown")
        unknown_test_class = create_class_analysis(
            name="TestUnknown",
            methods=(unknown_test_method,),
        )

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis_1 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class_1,))
        )
        test_file_analysis_2 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(unknown_test_class,))
        )

        source_method = create_method_analysis(name="get_name")
        source_class = create_class_analysis(
            name="User",
            methods=(source_method,),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            side_effect=(
                Success(test_file_analysis_1),
                Success(test_file_analysis_2),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(
                        SourceInventoryItem(
                            target_symbol=source_method,
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path_1,
                                    test_kind="unit",
                                    test_class_identity=test_class_1.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_method_1.identity
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    unknown_items=(
                        TestItem(
                            test_file_path=test_file_path_2,
                            test_kind="unit",
                            test_class_identity=unknown_test_class.identity,
                            test_cases=(
                                TestCase(
                                    test_case_identity=unknown_test_method.identity
                                ),
                            ),
                        ),
                    ),
                    unknown_cases=(),
                ),
            )
        )

    def test_success_when_multiple_test_files_include_unknown_case(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        test_file_1 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user.py"
        )
        test_file_2 = (
            workspace_context.workspace_root.path
            / "packages/project/tests/unit/test_user_extended.py"
        )
        test_file_path_1 = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_file_path_2 = ProjectRelativePath(Path("tests/unit/test_user_extended.py"))

        expected_source_file_path = ProjectRelativePath(Path("src/user.py"))

        test_method = create_method_analysis(name="test_success")
        test_class = create_class_analysis(
            name="TestUser_GetName",
            methods=(test_method,),
        )
        root_test_function = create_function_analysis(name="test_root_case")

        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_analysis_1 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(test_class,))
        )
        test_file_analysis_2 = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(root_test_function,))
        )

        source_method = create_method_analysis(name="get_name")
        source_class = create_class_analysis(
            name="User",
            methods=(source_method,),
        )
        source_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis(symbols=(source_class,))
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(test_file_1, test_file_2),
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            side_effect=(
                Success(test_file_analysis_1),
                Success(test_file_analysis_2),
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (expected_source_file_path, "unit", source_file_analysis)
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=None,
        )

        assert result == Success(
            (
                SourceInventory(
                    source_file_path=expected_source_file_path,
                    items=(
                        SourceInventoryItem(
                            target_symbol=source_method,
                            test_items=(
                                TestItem(
                                    test_file_path=test_file_path_1,
                                    test_kind="unit",
                                    test_class_identity=test_class.identity,
                                    test_cases=(
                                        TestCase(
                                            test_case_identity=test_method.identity
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    unknown_items=(),
                    unknown_cases=(
                        TestFunctionItem(
                            test_file_path=test_file_path_2,
                            test_kind="unit",
                            test_case=TestCase(
                                test_case_identity=root_test_function.identity,
                            ),
                        ),
                    ),
                ),
            )
        )

    def test_passes_file_mapping_config_to_get_expected_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_path = ProjectRelativePath(Path("tests/unit/module/test_user.py"))
        file_mapping_config = create_source_file_mappings(
            mappings=(
                create_source_file_mapping(
                    source_file_path=SourceRelativePath(Path("package/module/user.py")),
                    test_files_by_mode={
                        "unit": (
                            create_test_file_mapping(
                                file=Path("test_user_custom.py"),
                            ),
                        ),
                    },
                ),
            ),
        )

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(project_context.project_root / test_file_path,),
        )

        test_file_analysis = create_file_analysis_context(
            analysis=create_module_analysis()
        )
        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(test_file_analysis),
        )
        get_expected_source_file = mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Success(
                (
                    ProjectRelativePath(Path("src/package/module/user.py")),
                    "unit",
                    None,
                )
            ),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=file_mapping_config,
        )

        assert isinstance(result, Success)
        get_expected_source_file.assert_called_once_with(
            project_context=project_context,
            test_file_path=test_file_path,
            source_file_mapping_config=file_mapping_config,
        )

    def test_failure_when_expected_source_file_fails(
        self,
        mocker: MockerFixture,
    ) -> None:
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("src")),
            included_files=frozenset(),
        )
        project_root_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            source_root=ProjectRelativePath(Path("")),
            included_files=frozenset(),
        )

        test_file_path = ProjectRelativePath(Path("tests/unit/module/test_user.py"))
        error = GyomuTestError("failed to get expected source file")

        mocker.patch(
            "gyomu_test.inventory.existing.enumerate_files",
            return_value=(project_context.project_root / test_file_path,),
        )

        mocker.patch(
            "gyomu_test.inventory.existing.load_file_analysis_context",
            return_value=Success(
                create_file_analysis_context(analysis=create_module_analysis())
            ),
        )
        get_expected_source_file = mocker.patch(
            "gyomu_test.inventory.existing._get_expected_source_file",
            return_value=Failure(error),
        )

        result = collect_existing_test_inventory(
            workspace_context=workspace_context,
            project_context=project_context,
            project_root_context=project_root_context,
            source_file_mappings=create_source_file_mappings(),
        )

        assert result == Failure(error)
        get_expected_source_file.assert_called_once_with(
            project_context=project_context,
            test_file_path=test_file_path,
            source_file_mapping_config=create_source_file_mappings(),
        )
