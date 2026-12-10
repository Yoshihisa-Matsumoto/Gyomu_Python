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
from gyomu_schema.schemas.types import FullPath
from gyomu_test.error.test import GyomuTestError
from gyomu_test.inventory.expected import (
    _build_test_class_identity,
    _build_test_class_name,
    _build_test_file_path,
    _build_test_item,
    collect_source_inventory,
)
from pytest_mock import MockerFixture
from returns.result import Failure, Result, Success

from packages.python_analysis.test_support.helpers import (
    build_project_context,
    build_workspace_context,
    create_resolve_error,
    create_workspace_root,
)
from packages.schema.test_support.python_helpers import (
    create_class_analysis,
    create_declaration_identity,
    create_file_analysis_context,
    create_function_analysis,
    create_inner_class_analysis,
    create_method_analysis,
    create_module_analysis,
    create_variable_analysis,
    simple_create_declaration_identity,
)
from packages.schema.test_support.testing_helpers import create_test_item


class TestBuildTestClassName:
    def test_for_function(self) -> None:
        identity = simple_create_declaration_identity("my_package.user::create_user")

        assert _build_test_class_name(identity) == "TestCreateUser"

    def test_for_private_function(self) -> None:
        identity = simple_create_declaration_identity("my_package.user::_create_user")

        assert _build_test_class_name(identity) == "TestCreateUser"

    def test_for_class(self) -> None:
        identity = simple_create_declaration_identity("my_package.user::User")

        assert _build_test_class_name(identity) == "TestUser"

    def test_for_method(self) -> None:
        identity = create_declaration_identity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::validate_user"),
        )

        assert _build_test_class_name(identity) == "TestUser_ValidateUser"

    def test_for_method_with_snake_case_class_name(self) -> None:
        identity = create_declaration_identity(
            symbol_id=SymbolId("my_package.user::admin_user"),
            declaration_id=DeclarationId(".::validate_user"),
        )

        assert _build_test_class_name(identity) == "TestAdminUser_ValidateUser"

    def test_for_private_method(self) -> None:
        identity = create_declaration_identity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::_validate_user"),
        )

        assert _build_test_class_name(identity) == "TestUser_ValidateUser"

    def test_for_method_with_multiple_words(self) -> None:
        identity = DeclarationIdentity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::to_dict"),
        )

        assert _build_test_class_name(identity) == "TestUser_ToDict"


class TestExpectedBuildTestFilePath:
    def test_simple(
        self,
    ) -> None:
        project_context = build_project_context()
        test_path = _build_test_file_path(
            source_file_path=ProjectRelativePath(Path("src/my_package/user.py")),
            project=project_context,
        )
        assert test_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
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


class TestCollectSourceInventory:
    def test_success_simple_function(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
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
                            create_function_analysis(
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
            project_context=project_context, workspace_context=workspace_context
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
        assert source_item.target_identity == simple_create_declaration_identity(
            "my_package.user::validate"
        )
        assert source_item.target_kind == DeclarationKind.FUNCTION

        item = source_item.test_item
        assert item.test_file_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        assert item.test_kind == "unit"
        assert item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.my_package.test_user::TestValidate"
        )

    def test_success_pydantic_basemodel_class(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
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
                            ),
                        )
                    )
                )
            ),
        )
        mocker.patch(
            "gyomu_test.inventory.expected.inherits_from_pydantic_basemodel",
            return_value=Success(True),
        )

        result = collect_source_inventory(
            project_context=project_context, workspace_context=workspace_context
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
        assert source_item.target_identity == simple_create_declaration_identity(
            "my_package.user::User"
        )
        assert source_item.target_kind == DeclarationKind.CLASS
        item = source_item.test_item
        assert item.test_file_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        assert item.test_kind == "unit"
        assert item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.my_package.test_user::TestUser"
        )

    def test_success_class_with_function(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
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
                                        name="validate",
                                        identity=create_declaration_identity(
                                            symbol_id=SymbolId("my_package.user::User"),
                                            declaration_id=DeclarationId(".::validate"),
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
            project_context=project_context, workspace_context=workspace_context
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
        assert source_item.target_identity == create_declaration_identity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::validate"),
        )
        assert source_item.target_kind == DeclarationKind.METHOD
        item = source_item.test_item
        assert item.test_file_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        assert item.test_kind == "unit"
        assert item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.my_package.test_user::TestUser_Validate"
        )

    def test_return_empty_when_class_with_init_only(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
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
            project_context=project_context, workspace_context=workspace_context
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
                                methods=(
                                    create_method_analysis(
                                        name="validate",
                                        identity=create_declaration_identity(
                                            symbol_id=SymbolId("my_package.user::User"),
                                            declaration_id=DeclarationId(".::validate"),
                                        ),
                                    ),
                                    create_method_analysis(
                                        name="to_dict",
                                        identity=create_declaration_identity(
                                            symbol_id=SymbolId("my_package.user::User"),
                                            declaration_id=DeclarationId(".::to_dict"),
                                        ),
                                    ),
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
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 2

        source_item = inventory.items[0]
        assert source_item.target_identity == create_declaration_identity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::validate"),
        )
        assert source_item.target_kind == DeclarationKind.METHOD

        validate_item = source_item.test_item

        assert validate_item.test_file_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        assert validate_item.test_kind == "unit"
        assert validate_item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.my_package.test_user::TestUser_Validate"
        )
        assert not validate_item.test_cases

        source_item2 = inventory.items[1]
        assert source_item2.target_identity == create_declaration_identity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::to_dict"),
        )
        assert source_item2.target_kind == DeclarationKind.METHOD

        to_dict_item = source_item2.test_item

        assert to_dict_item.test_file_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        assert to_dict_item.test_kind == "unit"
        assert to_dict_item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.my_package.test_user::TestUser_ToDict"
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
                                methods=(
                                    create_method_analysis(
                                        name="validate",
                                        identity=create_declaration_identity(
                                            symbol_id=SymbolId("my_package.user::User"),
                                            declaration_id=DeclarationId(".::validate"),
                                        ),
                                    ),
                                ),
                            ),
                        )
                    )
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
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 2

        source_item = inventory.items[1]
        assert source_item.target_identity == simple_create_declaration_identity(
            "my_package.user::User"
        )
        assert source_item.target_kind == DeclarationKind.CLASS

        model_item = source_item.test_item

        assert model_item.test_file_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        assert model_item.test_kind == "unit"
        assert model_item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.my_package.test_user::TestUser"
        )
        assert not model_item.test_cases

        source_item2 = inventory.items[0]
        assert source_item2.target_identity == create_declaration_identity(
            symbol_id=SymbolId("my_package.user::User"),
            declaration_id=DeclarationId(".::validate"),
        )
        assert source_item2.target_kind == DeclarationKind.METHOD
        method_item = source_item2.test_item
        assert method_item.test_file_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        assert method_item.test_kind == "unit"
        assert method_item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.my_package.test_user::TestUser_Validate"
        )
        assert not method_item.test_cases

    def test_success_pydantic_basemodel_with_init_only(
        self, mocker: MockerFixture
    ) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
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
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 1

        source_item = inventory.items[0]
        assert source_item.target_identity == simple_create_declaration_identity(
            "my_package.user::User"
        )
        assert source_item.target_kind == DeclarationKind.CLASS

        model_item = source_item.test_item

        assert model_item.test_file_path == ProjectRelativePath(
            Path("tests/unit/my_package/test_user.py")
        )
        assert model_item.test_kind == "unit"
        assert model_item.test_class_identity == simple_create_declaration_identity(
            "packages.project.tests.unit.my_package.test_user::TestUser"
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

        result = collect_source_inventory(project_context, workspace_context)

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
        ].target_identity == simple_create_declaration_identity(
            "my_package.user::create_user"
        )

        order_inventory = inventories_by_path[order_path]
        assert len(order_inventory.items) == 1
        assert order_inventory.items[
            0
        ].target_identity == simple_create_declaration_identity(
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

        result = collect_source_inventory(project_context, workspace_context)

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

        result = collect_source_inventory(project_context, workspace_context)

        assert isinstance(result, Success)
        assert result.unwrap() == ()
        mock_load.assert_not_called()

    def test_ignore_inner_class(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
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

        result = collect_source_inventory(project_context, workspace_context)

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
        )
        workspace_context = build_workspace_context(
            workspace_root=create_workspace_root(path=FullPath(Path("/tmp")))
        )
        outer_class = create_class_analysis(
            name="User",
            identity=simple_create_declaration_identity("my_package.user::User"),
            methods=(
                create_method_analysis(
                    name="validate",
                    identity=simple_create_declaration_identity(
                        "my_package.user::User.validate"
                    ),
                ),
            ),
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

        result = collect_source_inventory(project_context, workspace_context)

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 1

        inventory = inventories[0]
        assert len(inventory.items) == 1
        assert inventory.items[0].target_identity == simple_create_declaration_identity(
            "my_package.user::User.validate"
        )

    def test_empty_without_in_scope_symbol(self, mocker: MockerFixture) -> None:
        project_context = build_project_context(
            project_root=FullPath(Path("/tmp/packages/project")),
            included_files=frozenset(
                (ProjectRelativePath(Path("src/my_package/user.py")),)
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
            project_context=project_context, workspace_context=workspace_context
        )

        assert isinstance(result, Success)
        inventories = result.unwrap()
        assert len(inventories) == 0
