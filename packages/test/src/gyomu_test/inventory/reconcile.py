from dataclasses import dataclass
from typing import Literal

from gyomu_schema.schemas.config.test.file_mappings import IndependentTestFiles
from gyomu_schema.schemas.python.symbol_base import DeclarationKind
from gyomu_schema.schemas.python.types import DeclarationIdentity, ProjectRelativePath
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestFunctionItem,
    TestItem,
)
from gyomu_schema.schemas.types import FullPath

TestInventoryMismatchKind = Literal[
    "missing-source-file",
    "missing-test-class",
    "unknown-test-class",
    "top-level-test-function",
    "duplicate-test-class",
    "unnecessary-test-file",
    "independent-test-has-source-file",
]


@dataclass(frozen=True)
class TestInventoryMismatch:
    __test__ = False
    kind: TestInventoryMismatchKind
    source_item: SourceInventoryItem | None = None
    test_item: TestItem | None = None
    test_case: TestFunctionItem | None = None


@dataclass(frozen=True)
class TestInventoryReconcileResult:
    __test__ = False
    mismatches: tuple[TestInventoryMismatch, ...]


def _is_optional_test_target(item: SourceInventoryItem) -> bool:
    # if item.target_symbol.kind != DeclarationKind.METHOD:
    #     return False
    return (
        item.target_symbol.name.startswith("_")
        or item.target_symbol.identity.get_symbol_name().startswith("_")
        or item.target_symbol.kind == DeclarationKind.TYPEALIAS
    )


def _file_exists(project_root_path: FullPath, file_path: ProjectRelativePath) -> bool:
    return (project_root_path / file_path).exists()


def _is_indenpendent_test(
    test_file_path: ProjectRelativePath,
    independent_test_files: IndependentTestFiles | None,
) -> bool:
    if independent_test_files is None:
        return False

    for file in independent_test_files.files:
        if file.test_file_path == test_file_path:
            return True
    return False


def reconcile(
    existing: tuple[SourceInventory, ...],
    expected: tuple[SourceInventory, ...],
    project_root_path: FullPath,
    independent_test_files: IndependentTestFiles | None,
    excluded_unit_test_targets: tuple[DeclarationIdentity, ...] | None,
) -> TestInventoryReconcileResult:

    existing_items_by_target: dict[DeclarationIdentity, list[SourceInventoryItem]] = {}

    for inventory in existing:
        for inventory_item in inventory.items:
            existing_items_by_target.setdefault(
                inventory_item.target_symbol.identity, []
            ).append(inventory_item)

    mismatches: list[TestInventoryMismatch] = []

    for inventory in expected:
        for expected_item in inventory.items:
            existing_items = existing_items_by_target.get(
                expected_item.target_symbol.identity, []
            )

            # このターゲットにはテストを作成しない。
            # 既存のテストクラスは削除候補として報告する。
            if not expected_item.test_items:
                for existing_item in existing_items:
                    for existing_test_item in existing_item.test_items:
                        mismatches.append(
                            TestInventoryMismatch(
                                kind="unnecessary-test-file",
                                test_item=existing_test_item,
                            )
                        )
                continue

            expected_file_paths = {
                test_item.test_file_path for test_item in expected_item.test_items
            }

            # 期待するテストファイルの欠落を検出する。
            for expected_test_item in expected_item.test_items:
                has_matching_item = any(
                    test_item.test_file_path == expected_test_item.test_file_path
                    for item in existing_items
                    for test_item in item.test_items
                )

                if not has_matching_item:
                    if (
                        excluded_unit_test_targets is not None
                        and expected_item.target_symbol.identity
                        in excluded_unit_test_targets
                    ):
                        continue

                    if _is_optional_test_target(expected_item):
                        continue

                    mismatches.append(
                        TestInventoryMismatch(
                            kind="missing-test-class",
                            source_item=expected_item,
                            test_item=expected_test_item,
                        )
                    )

            # 期待するテストファイルが1つ以上存在する場合、
            # 期待するファイルに含まれないテストクラスを検出する。
            has_matching_expected_file = any(
                test_item.test_file_path in expected_file_paths
                for item in existing_items
                for test_item in item.test_items
            )
            # print("expected_file_paths:", expected_file_paths)
            # print(
            #     "existing_test_file_paths:",
            #     [
            #         test_item.test_file_path
            #         for item in existing_items
            #         for test_item in item.test_items
            #     ],
            # )
            # print("has_matching_expected_file:", has_matching_expected_file)
            if has_matching_expected_file:
                for existing_item in existing_items:
                    for existing_test_item in existing_item.test_items:
                        if existing_test_item.test_file_path not in expected_file_paths:
                            mismatches.append(
                                TestInventoryMismatch(
                                    kind="duplicate-test-class",
                                    source_item=existing_item,
                                    test_item=existing_test_item,
                                )
                            )

    for inventory in existing:
        source_path_exist = _file_exists(
            project_root_path=project_root_path,
            file_path=inventory.source_file_path,
        )

        for source_item in inventory.items:
            for test_item in source_item.test_items:
                if _is_indenpendent_test(
                    test_file_path=test_item.test_file_path,
                    independent_test_files=independent_test_files,
                ):
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="independent-test-has-source-file", test_item=test_item
                        )
                    )

        for test_item in inventory.unknown_items:
            if not source_path_exist:
                if not _is_indenpendent_test(
                    test_file_path=test_item.test_file_path,
                    independent_test_files=independent_test_files,
                ):
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="missing-source-file",
                            test_item=test_item,
                        )
                    )
            else:
                if _is_indenpendent_test(
                    test_file_path=test_item.test_file_path,
                    independent_test_files=independent_test_files,
                ):
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="independent-test-has-source-file",
                            test_item=test_item,
                        )
                    )
                else:
                    if test_item.test_kind == "integration":
                        continue
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="unknown-test-class",
                            test_item=test_item,
                        )
                    )

        for case in inventory.unknown_cases:
            if not source_path_exist:
                if not _is_indenpendent_test(
                    test_file_path=case.test_file_path,
                    independent_test_files=independent_test_files,
                ):
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="missing-source-file",
                            test_case=case,
                        )
                    )
            else:
                if _is_indenpendent_test(
                    test_file_path=case.test_file_path,
                    independent_test_files=independent_test_files,
                ):
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="independent-test-has-source-file",
                            test_case=case,
                        )
                    )
                else:
                    if case.test_kind == "integration":
                        continue
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="top-level-test-function",
                            test_case=case,
                        )
                    )

    return TestInventoryReconcileResult(mismatches=tuple(mismatches))
