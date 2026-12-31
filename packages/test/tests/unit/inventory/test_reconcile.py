from pathlib import Path

from gyomu_schema.schemas.config.test.file_mappings import (
    IndependentTestFile,
    IndependentTestFiles,
)
from gyomu_schema.schemas.python.types import ProjectRelativePath, PythonPath
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestCase,
    TestFunctionItem,
    TestItem,
)
from gyomu_schema.schemas.types import FullPath
from gyomu_test.inventory.reconcile import (
    TestInventoryMismatch,
    TestInventoryReconcileResult,
    reconcile,
)
from pytest_mock import MockerFixture

from packages.schema.test_support.python_helpers import (
    build_declaration_identity_for_class,
    build_declaration_identity_for_function,
    create_function_analysis,
    create_type_alias_analysis,
    simple_create_declaration_identity,
)
from packages.schema.test_support.testing_helpers import (
    create_test_item,
)


class TestReconcile:
    def test_missing_test_class_when_expected_item_has_no_existing_match(
        self, mocker: MockerFixture
    ) -> None:
        source_item = SourceInventoryItem(
            target_symbol=create_function_analysis(
                name="validate_user",
                identity=build_declaration_identity_for_function(
                    module_path=PythonPath("package.user"),
                    function_name="validate_user",
                ),
            ),
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package.test_user.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_user"
                        ),
                        class_name="TestValidateUser",
                    ),
                    test_cases=(),
                ),
            ),
        )
        expected = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(source_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))

        result = reconcile(
            existing=(),
            expected=expected,
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="missing-test-class",
                    source_item=source_item,
                    test_item=source_item.test_items[0],
                ),
            )
        )

    def test_unknown_test_class_when_existing_item_has_no_source_match(
        self, mocker: MockerFixture
    ) -> None:
        test_item = TestItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package.test_user.py")),
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestLegacyUser",
            ),
            test_cases=(),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(test_item,),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=True)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="unknown-test-class",
                    test_item=test_item,
                ),
            )
        )

    def test_integration_no_unknown_test_class_when_existing_item_has_no_source_match(
        self, mocker: MockerFixture
    ) -> None:
        test_item = TestItem(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/package.test_user.py")
            ),
            test_kind="integration",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath(
                    "packages.package.tests.integration.package.test_user"
                ),
                class_name="TestLegacyUser",
            ),
            test_cases=(),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(test_item,),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=True)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(mismatches=())

    def test_unknown_test_class_when_existing_item_has_no_source_file(
        self, mocker: MockerFixture
    ) -> None:
        test_item = TestItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package.test_user.py")),
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestLegacyUser",
            ),
            test_cases=(),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(test_item,),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=False)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="missing-source-file",
                    test_item=test_item,
                ),
            )
        )

    def test_top_level_test_function_when_existing_case_has_no_source_class(
        self, mocker: MockerFixture
    ) -> None:
        test_case = TestFunctionItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package/test_user.py")),
            test_kind="unit",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.unit.package.test_user"
                    ),
                    function_name="test_validate_user",
                )
            ),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(),
                unknown_cases=(test_case,),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=True)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="top-level-test-function",
                    test_case=test_case,
                ),
            )
        )

    def test_integration_no_top_level_function_without_source_class(
        self, mocker: MockerFixture
    ) -> None:
        test_case = TestFunctionItem(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/package/test_user.py")
            ),
            test_kind="integration",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.integration.package.test_user"
                    ),
                    function_name="test_validate_user",
                )
            ),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(),
                unknown_cases=(test_case,),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=True)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(mismatches=())

    def test_top_level_test_function_when_existing_case_has_no_source_file(
        self, mocker: MockerFixture
    ) -> None:
        test_case = TestFunctionItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package/test_user.py")),
            test_kind="unit",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.unit.package.test_user"
                    ),
                    function_name="test_validate_user",
                )
            ),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(),
                unknown_cases=(test_case,),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=False)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="missing-source-file",
                    test_case=test_case,
                ),
            )
        )

    def test_no_mismatch_when_target_exists_in_another_inventory(
        self,
    ) -> None:
        source_item = SourceInventoryItem(
            target_symbol=create_function_analysis(
                name="validate_user",
                identity=build_declaration_identity_for_function(
                    module_path=PythonPath("package.user"),
                    function_name="validate_user",
                ),
            ),
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package.test_user.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_user"
                        ),
                        class_name="TestValidateUser",
                    ),
                    test_cases=(),
                ),
            ),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/other.py")),
                items=(),
                unknown_items=(),
                unknown_cases=(),
            ),
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(source_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        expected = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(source_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        result = reconcile(
            existing=existing,
            expected=expected,
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(mismatches=())

    def test_missing_test_class_when_existing_match_is_in_another_test_file(
        self, mocker: MockerFixture
    ) -> None:
        target_identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"),
            function_name="validate_user",
        )
        expected_item = SourceInventoryItem(
            target_symbol=create_function_analysis(
                name="validate_user",
                identity=target_identity,
            ),
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_user.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_user"
                        ),
                        class_name="TestValidateUser",
                    ),
                    test_cases=(),
                ),
            ),
        )
        existing_item = SourceInventoryItem(
            target_symbol=create_function_analysis(
                name="validate_user",
                identity=target_identity,
            ),
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_order.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_order"
                        ),
                        class_name="TestValidateUser",
                    ),
                    test_cases=(),
                ),
            ),
        )

        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(existing_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        expected = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(expected_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=True)
        result = reconcile(
            existing=existing,
            expected=expected,
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="missing-test-class",
                    source_item=expected_item,
                    test_item=expected_item.test_items[0],
                ),
            )
        )

    def test_no_mismatch_when_expected_test_classes_exist_in_expected_files(
        self,
        mocker: MockerFixture,
    ) -> None:
        target_identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"),
            function_name="validate_user",
        )
        target_symbol = create_function_analysis(
            name="validate_user",
            identity=target_identity,
        )
        first_test_item = TestItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package/test_user.py")),
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )
        second_test_item = TestItem(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/package/test_user.py")
            ),
            test_kind="integration",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath(
                    "packages.package.tests.integration.package.test_user"
                ),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )
        source_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(first_test_item, second_test_item),
        )
        inventory = SourceInventory(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            items=(source_item,),
            unknown_items=(),
            unknown_cases=(),
        )
        project_root_path = FullPath(Path("/tmp"))

        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(inventory,),
            expected=(inventory,),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(mismatches=())

    def test_missing_test_class_only_for_unmatched_item_when_multiple_items_exist(
        self,
    ) -> None:
        validate_user_item = SourceInventoryItem(
            target_symbol=create_function_analysis(
                name="validate_user",
                identity=build_declaration_identity_for_function(
                    module_path=PythonPath("package.user"),
                    function_name="validate_user",
                ),
            ),
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_user.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_user"
                        ),
                        class_name="TestValidateUser",
                    ),
                    test_cases=(),
                ),
            ),
        )
        create_user_item = SourceInventoryItem(
            target_symbol=create_function_analysis(
                name="create_user",
                identity=build_declaration_identity_for_function(
                    module_path=PythonPath("package.user"),
                    function_name="create_user",
                ),
            ),
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_user.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_user"
                        ),
                        class_name="TestCreateUser",
                    ),
                    test_cases=(),
                ),
            ),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(validate_user_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        expected = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(validate_user_item, create_user_item),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        result = reconcile(
            existing=existing,
            expected=expected,
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="missing-test-class",
                    source_item=create_user_item,
                    test_item=create_user_item.test_items[0],
                ),
            )
        )

    def test_duplicate_test_class_when_same_target_exists_in_another_file(
        self,
    ) -> None:
        target_identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"),
            function_name="validate_user",
        )
        expected_item = SourceInventoryItem(
            target_symbol=create_function_analysis(
                name="validate_user",
                identity=target_identity,
            ),
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_user.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_user"
                        ),
                        class_name="TestValidateUser",
                    ),
                    test_cases=(),
                ),
            ),
        )
        duplicate_item = SourceInventoryItem(
            target_symbol=create_function_analysis(
                name="validate_user",
                identity=target_identity,
            ),
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_order.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_order"
                        ),
                        class_name="TestValidateUser",
                    ),
                    test_cases=(),
                ),
            ),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(expected_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(duplicate_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        expected = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(expected_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))

        result = reconcile(
            existing=existing,
            expected=expected,
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="duplicate-test-class",
                    source_item=duplicate_item,
                    test_item=duplicate_item.test_items[0],
                ),
            )
        )

    def test_missing_test_class_when_only_one_of_multiple_test_files_exists(
        self,
    ) -> None:
        target_identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"),
            function_name="validate_user",
        )
        target_symbol = create_function_analysis(
            name="validate_user",
            identity=target_identity,
        )
        unit_test_item = TestItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package/test_user.py")),
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )
        integration_test_item = TestItem(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/package/test_user.py")
            ),
            test_kind="integration",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath(
                    "packages.package.tests.integration.package.test_user"
                ),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )

        existing_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(unit_test_item,),
        )
        expected_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(unit_test_item, integration_test_item),
        )

        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(existing_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )
        expected = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(expected_item,),
                unknown_items=(),
                unknown_cases=(),
            ),
        )

        result = reconcile(
            existing=existing,
            expected=expected,
            project_root_path=FullPath(Path("/tmp")),
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="missing-test-class",
                    source_item=expected_item,
                    test_item=integration_test_item,
                ),
            )
        )

    def test_unnecessary_test_file_when_expected_item_has_no_test_items(
        self,
        mocker: MockerFixture,
    ) -> None:
        target_identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"),
            function_name="validate_user",
        )
        target_symbol = create_function_analysis(
            identity=target_identity,
        )

        existing_test_item = create_test_item(
            test_file_path=ProjectRelativePath(Path("tests/unit/package/test_user.py")),
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("tests.unit.package.test_user"),
                class_name="TestValidateUser",
            ),
        )

        existing_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(existing_test_item,),
        )
        expected_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(),
        )

        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(
                SourceInventory(
                    source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                    items=(existing_item,),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            ),
            expected=(
                SourceInventory(
                    source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                    items=(expected_item,),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            ),
            project_root_path=FullPath(Path("/tmp/project")),
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="unnecessary-test-file",
                    test_item=existing_test_item,
                ),
            )
        )

    def test_missing_and_duplicate_test_classes_when_expected_file_is_missing(
        self,
        mocker: MockerFixture,
    ) -> None:
        target_identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"),
            function_name="get_user",
        )
        target = create_function_analysis(
            identity=target_identity,
        )

        expected_item = SourceInventoryItem(
            target_symbol=target,
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_user.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath("tests.unit.package.test_user"),
                        class_name="TestGetUser",
                    ),
                    test_cases=(),
                ),
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/integration/package/test_user.py")
                    ),
                    test_kind="integration",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath("tests.integration.package.test_user"),
                        class_name="TestGetUser",
                    ),
                    test_cases=(),
                ),
            ),
        )

        existing_item = SourceInventoryItem(
            target_symbol=target,
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_user.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath("tests.unit.package.test_user"),
                        class_name="TestGetUser",
                    ),
                    test_cases=(),
                ),
                TestItem(
                    test_file_path=ProjectRelativePath(
                        Path("tests/unit/package/test_user_extra.py")
                    ),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath("tests.unit.package.test_user_extra"),
                        class_name="TestGetUserExtra",
                    ),
                    test_cases=(),
                ),
            ),
        )

        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(
                SourceInventory(
                    source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                    items=(existing_item,),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            ),
            expected=(
                SourceInventory(
                    source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                    items=(expected_item,),
                    unknown_items=(),
                    unknown_cases=(),
                ),
            ),
            project_root_path=FullPath(Path("/tmp/project")),
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == (
            TestInventoryMismatch(
                kind="missing-test-class",
                source_item=expected_item,
                test_item=expected_item.test_items[1],
            ),
            TestInventoryMismatch(
                kind="duplicate-test-class",
                source_item=existing_item,
                test_item=existing_item.test_items[1],
            ),
        )

    def test_independent_test_when_expected_test_classes_exist_in_expected_files(
        self,
        mocker: MockerFixture,
    ) -> None:
        target_identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"),
            function_name="validate_user",
        )
        target_symbol = create_function_analysis(
            name="validate_user",
            identity=target_identity,
        )
        first_test_item = TestItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package/test_user.py")),
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )
        second_test_item = TestItem(
            test_file_path=ProjectRelativePath(
                Path("tests/integration/package/test_user.py")
            ),
            test_kind="integration",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath(
                    "packages.package.tests.integration.package.test_user"
                ),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )
        source_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(first_test_item, second_test_item),
        )
        inventory = SourceInventory(
            source_file_path=ProjectRelativePath(Path("src/package/user.py")),
            items=(source_item,),
            unknown_items=(),
            unknown_cases=(),
        )
        project_root_path = FullPath(Path("/tmp"))

        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        independent_call = mocker.patch(
            "gyomu_test.inventory.reconcile._is_indenpendent_test",
            side_effect=[True, False],
        )

        result = reconcile(
            existing=(inventory,),
            expected=(inventory,),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )
        assert independent_call.call_count == 2
        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="independent-test-has-source-file",
                    test_item=first_test_item,
                ),
            )
        )

    def test_independent_test_when_existing_item_has_source_match(
        self, mocker: MockerFixture
    ) -> None:
        test_item = TestItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package.test_user.py")),
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestLegacyUser",
            ),
            test_cases=(),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(test_item,),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch(
            "gyomu_test.inventory.reconcile._is_indenpendent_test",
            return_value=True,
        )
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=True)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="independent-test-has-source-file",
                    test_item=test_item,
                ),
            )
        )

    def test_independent_test_when_existing_case_has_source_file(
        self, mocker: MockerFixture
    ) -> None:
        test_case = TestFunctionItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package/test_user.py")),
            test_kind="unit",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.unit.package.test_user"
                    ),
                    function_name="test_validate_user",
                )
            ),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(),
                unknown_cases=(test_case,),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch(
            "gyomu_test.inventory.reconcile._is_indenpendent_test",
            return_value=True,
        )
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=True)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="independent-test-has-source-file",
                    test_case=test_case,
                ),
            )
        )

    def test_independent_test_when_existing_item_has_no_source_match(
        self, mocker: MockerFixture
    ) -> None:
        test_item = TestItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package.test_user.py")),
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestLegacyUser",
            ),
            test_cases=(),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(test_item,),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch(
            "gyomu_test.inventory.reconcile._is_indenpendent_test",
            return_value=True,
        )
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=False)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(mismatches=())

    def test_independent_test_when_existing_case_has_no_source_file(
        self, mocker: MockerFixture
    ) -> None:
        test_case = TestFunctionItem(
            test_file_path=ProjectRelativePath(Path("tests/unit/package/test_user.py")),
            test_kind="unit",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.unit.package.test_user"
                    ),
                    function_name="test_validate_user",
                )
            ),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(),
                unknown_cases=(test_case,),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch(
            "gyomu_test.inventory.reconcile._is_indenpendent_test",
            return_value=True,
        )
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=False)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(mismatches=())

    def test_independent_test_when_existing_integration_has_source_match(
        self, mocker: MockerFixture
    ) -> None:
        test_item = TestItem(
            test_file_path=ProjectRelativePath(Path("tests/integration/test_user.py")),
            test_kind="integration",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.integration.test_user"),
                class_name="TestLegacyUser",
            ),
            test_cases=(),
        )
        existing = (
            SourceInventory(
                source_file_path=ProjectRelativePath(Path("src/package/user.py")),
                items=(),
                unknown_items=(test_item,),
                unknown_cases=(),
            ),
        )
        project_root_path = FullPath(Path("/tmp"))
        mocker.patch(
            "gyomu_test.inventory.reconcile._is_indenpendent_test",
            return_value=True,
        )
        mocker.patch("gyomu_test.inventory.reconcile._file_exists", return_value=True)
        result = reconcile(
            existing=existing,
            expected=(),
            project_root_path=project_root_path,
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result == TestInventoryReconcileResult(
            mismatches=(
                TestInventoryMismatch(
                    kind="independent-test-has-source-file",
                    test_item=test_item,
                ),
            )
        )

    def test_no_missing_test_class_when_target_is_excluded(
        self,
        mocker: MockerFixture,
    ) -> None:
        identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"), function_name="validate_user"
        )
        source_file_path = ProjectRelativePath(Path("src/package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/package/test_user.py"))
        target_symbol = create_function_analysis(
            name="validate_user",
            identity=identity,
        )
        test_item = create_test_item(
            test_file_path=test_file_path,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("tests.unit.package.test_user"),
                class_name="TestValidateUser",
            ),
        )
        expected_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(test_item,),
        )
        expected_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(expected_item,),
            unknown_items=(),
            unknown_cases=(),
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(),
            expected=(expected_inventory,),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=None,
            excluded_unit_test_targets=(identity,),
        )

        assert result == TestInventoryReconcileResult(mismatches=())

    def test_independent_test_has_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        identity = simple_create_declaration_identity("my_package.user::User")
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        target_symbol = create_function_analysis(
            name="User",
            identity=identity,
        )
        test_item = TestItem(
            test_file_path=test_file_path,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestUser",
            ),
            test_cases=(),
        )
        source_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(test_item,),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(source_item,),
            unknown_items=(),
            unknown_cases=(),
        )
        independent_test_files = IndependentTestFiles(
            files=(IndependentTestFile(test_file_path=test_file_path),)
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=independent_test_files,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == (
            TestInventoryMismatch(
                kind="independent-test-has-source-file",
                test_item=source_item.test_items[0],
            ),
        )

    def test_independent_unknown_test_class_has_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_item = TestItem(
            test_file_path=test_file_path,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestUser",
            ),
            test_cases=(),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(),
            unknown_items=(test_item,),
            unknown_cases=(),
        )
        independent_test_files = IndependentTestFiles(
            files=(IndependentTestFile(test_file_path=test_file_path),)
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=independent_test_files,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == (
            TestInventoryMismatch(
                kind="independent-test-has-source-file",
                test_item=test_item,
            ),
        )

    def test_independent_unknown_test_case_has_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_case = TestFunctionItem(
            test_file_path=test_file_path,
            test_kind="unit",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.unit.package.test_user"
                    ),
                    function_name="test_user",
                ),
            ),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(),
            unknown_items=(),
            unknown_cases=(test_case,),
        )
        independent_test_files = IndependentTestFiles(
            files=(IndependentTestFile(test_file_path=test_file_path),)
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=independent_test_files,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == (
            TestInventoryMismatch(
                kind="independent-test-has-source-file",
                test_case=test_case,
            ),
        )

    def test_independent_unknown_test_class_without_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_item = TestItem(
            test_file_path=test_file_path,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestUser",
            ),
            test_cases=(),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(),
            unknown_items=(test_item,),
            unknown_cases=(),
        )
        independent_test_files = IndependentTestFiles(
            files=(IndependentTestFile(test_file_path=test_file_path),)
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=False,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=independent_test_files,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == ()

    def test_independent_unknown_test_case_without_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_case = TestFunctionItem(
            test_file_path=test_file_path,
            test_kind="unit",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.unit.package.test_user"
                    ),
                    function_name="test_user",
                ),
            ),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(),
            unknown_items=(),
            unknown_cases=(test_case,),
        )
        independent_test_files = IndependentTestFiles(
            files=(IndependentTestFile(test_file_path=test_file_path),)
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=False,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=independent_test_files,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == ()

    def test_unknown_test_class_without_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_item = TestItem(
            test_file_path=test_file_path,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestUser",
            ),
            test_cases=(),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(),
            unknown_items=(test_item,),
            unknown_cases=(),
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=False,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == (
            TestInventoryMismatch(
                kind="missing-source-file",
                test_item=test_item,
            ),
        )

    def test_unknown_test_case_without_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/test_user.py"))
        test_case = TestFunctionItem(
            test_file_path=test_file_path,
            test_kind="unit",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.unit.package.test_user"
                    ),
                    function_name="test_user",
                ),
            ),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(),
            unknown_items=(),
            unknown_cases=(test_case,),
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=False,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == (
            TestInventoryMismatch(
                kind="missing-source-file",
                test_case=test_case,
            ),
        )

    def test_unknown_integration_test_class_with_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/integration/test_user.py"))
        test_item = TestItem(
            test_file_path=test_file_path,
            test_kind="integration",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath(
                    "packages.package.tests.integration.package.test_user"
                ),
                class_name="TestUser",
            ),
            test_cases=(),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(),
            unknown_items=(test_item,),
            unknown_cases=(),
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == ()

    def test_unknown_integration_test_case_with_source_file(
        self,
        mocker: MockerFixture,
    ) -> None:
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/integration/test_user.py"))
        test_case = TestFunctionItem(
            test_file_path=test_file_path,
            test_kind="integration",
            test_case=TestCase(
                test_case_identity=build_declaration_identity_for_function(
                    module_path=PythonPath(
                        "packages.package.tests.integration.package.test_user"
                    ),
                    function_name="test_user",
                ),
            ),
        )
        existing_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(),
            unknown_items=(),
            unknown_cases=(test_case,),
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(existing_inventory,),
            expected=(),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == ()

    def test_missing_test_class_when_targets_are_not_excluded(
        self,
        mocker: MockerFixture,
    ) -> None:
        identity = simple_create_declaration_identity("my_package.user::User")
        source_file_path = ProjectRelativePath(Path("src/my_package/user.py"))
        target_symbol = create_function_analysis(
            name="User",
            identity=identity,
        )
        expected_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(
                TestItem(
                    test_file_path=ProjectRelativePath(Path("tests/unit/test_user.py")),
                    test_kind="unit",
                    test_class_identity=build_declaration_identity_for_class(
                        module_path=PythonPath(
                            "packages.package.tests.unit.package.test_user"
                        ),
                        class_name="TestUser",
                    ),
                    test_cases=(),
                ),
            ),
        )
        expected_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(expected_item,),
            unknown_items=(),
            unknown_cases=(),
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(),
            expected=(expected_inventory,),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=None,
            excluded_unit_test_targets=None,
        )

        assert result.mismatches == (
            TestInventoryMismatch(
                kind="missing-test-class",
                source_item=expected_item,
                test_item=expected_item.test_items[0],
            ),
        )

    def test_no_mismatch_when_only_expected_has_type_alias(
        self,
        mocker: MockerFixture,
    ) -> None:
        identity = build_declaration_identity_for_function(
            module_path=PythonPath("package.user"), function_name="validate_user"
        )
        source_file_path = ProjectRelativePath(Path("src/package/user.py"))
        test_file_path = ProjectRelativePath(Path("tests/unit/package/test_user.py"))
        target_symbol = create_type_alias_analysis(
            name="SymbolAnalysis",
            identity=identity,
        )
        test_item = create_test_item(
            test_file_path=test_file_path,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("tests.unit.package.test_user"),
                class_name="TestSymbolAnalysis",
            ),
        )
        expected_item = SourceInventoryItem(
            target_symbol=target_symbol,
            test_items=(test_item,),
        )
        expected_inventory = SourceInventory(
            source_file_path=source_file_path,
            items=(expected_item,),
            unknown_items=(),
            unknown_cases=(),
        )
        mocker.patch(
            "gyomu_test.inventory.reconcile._file_exists",
            return_value=True,
        )

        result = reconcile(
            existing=(),
            expected=(expected_inventory,),
            project_root_path=FullPath(Path("/project")),
            independent_test_files=None,
            excluded_unit_test_targets=(),
        )

        assert result == TestInventoryReconcileResult(mismatches=())
