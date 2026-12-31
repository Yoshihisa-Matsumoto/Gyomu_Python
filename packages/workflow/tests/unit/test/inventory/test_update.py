from pathlib import Path

from gyomu_schema.schemas.python.types import ProjectRelativePath, PythonPath
from gyomu_schema.schemas.testing.inventory import TestItem
from gyomu_test.inventory.reconcile import TestInventoryMismatch
from gyomu_workflow.test.inventory.update import _group_missing_test_classes_by_file

from packages.schema.test_support.python_helpers import (
    build_declaration_identity_for_class,
)


class TestGroupsMissingTestClassesByTestFile:
    def test(self) -> None:
        first_file = ProjectRelativePath(Path("tests/unit/package/test_user.py"))
        second_file = ProjectRelativePath(Path("tests/unit/package/test_order.py"))
        first_item = TestItem(
            test_file_path=first_file,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )
        first_mismatch = TestInventoryMismatch(
            kind="missing-test-class",
            test_item=first_item,
        )
        second_item = TestItem(
            test_file_path=second_file,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath(
                    "packages.package.tests.unit.package.test_order"
                ),
                class_name="TestValidateOrder",
            ),
            test_cases=(),
        )
        second_mismatch = TestInventoryMismatch(
            kind="missing-test-class",
            test_item=second_item,
        )

        result = _group_missing_test_classes_by_file(
            mismatches=(first_mismatch, second_mismatch),
        )

        assert result == {
            first_file: [first_mismatch],
            second_file: [second_mismatch],
        }

    def test_when_multiple_missing_classes_in_same_file(self) -> None:
        test_file = ProjectRelativePath(Path("tests/unit/package/test_user.py"))
        first_item = TestItem(
            test_file_path=test_file,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )
        first_mismatch = TestInventoryMismatch(
            kind="missing-test-class",
            test_item=first_item,
        )
        second_item = TestItem(
            test_file_path=test_file,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestCreateUser",
            ),
            test_cases=(),
        )
        second_mismatch = TestInventoryMismatch(
            kind="missing-test-class",
            test_item=second_item,
        )
        result = _group_missing_test_classes_by_file(
            mismatches=(
                first_mismatch,
                second_mismatch,
            ),
        )

        assert result == {
            test_file: [first_mismatch, second_mismatch],
        }

    def test_ignores_other_mismatch_kinds(self) -> None:
        test_file = ProjectRelativePath(Path("tests/unit/package/test_user.py"))
        item = TestItem(
            test_file_path=test_file,
            test_kind="unit",
            test_class_identity=build_declaration_identity_for_class(
                module_path=PythonPath("packages.package.tests.unit.package.test_user"),
                class_name="TestValidateUser",
            ),
            test_cases=(),
        )

        result = _group_missing_test_classes_by_file(
            mismatches=(
                TestInventoryMismatch(
                    kind="unknown-test-class",
                    test_item=item,
                ),
                TestInventoryMismatch(
                    kind="duplicate-test-class",
                    test_item=item,
                ),
            ),
        )

        assert result == {}

    def test_ignores_missing_test_class_without_test_item(self) -> None:
        result = _group_missing_test_classes_by_file(
            mismatches=(
                TestInventoryMismatch(
                    kind="missing-test-class",
                    test_item=None,
                ),
            ),
        )

        assert result == {}
