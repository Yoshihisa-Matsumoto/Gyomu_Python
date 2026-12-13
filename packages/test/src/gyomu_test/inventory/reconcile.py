from dataclasses import dataclass
from typing import Literal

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
    return item.target_symbol.name.startswith("_")


def _file_exists(project_root_path: FullPath, file_path: ProjectRelativePath) -> bool:
    return (project_root_path / file_path).exists()


def reconcile(
    existing: tuple[SourceInventory, ...],
    expected: tuple[SourceInventory, ...],
    project_root_path: FullPath,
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
            expected_file_path = expected_item.test_item.test_file_path

            matching_items = [
                item
                for item in existing_items
                if item.test_item.test_file_path == expected_file_path
            ]

            if not matching_items:
                if _is_optional_test_target(expected_item):
                    continue

                mismatches.append(
                    TestInventoryMismatch(
                        kind="missing-test-class",
                        source_item=expected_item,
                    )
                )
                continue

            for inventory_item in existing_items:
                if inventory_item.test_item.test_file_path != expected_file_path:
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="duplicate-test-class",
                            source_item=inventory_item,
                        )
                    )

    for inventory in existing:
        source_path_exist = _file_exists(
            project_root_path=project_root_path,
            file_path=inventory.source_file_path,
        )
        for test_item in inventory.unknown_items:
            if not source_path_exist:
                mismatches.append(
                    TestInventoryMismatch(
                        kind="missing-source-file", test_item=test_item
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
                mismatches.append(
                    TestInventoryMismatch(
                        kind="missing-source-file",
                        test_case=case,
                    )
                )
            else:
                mismatches.append(
                    TestInventoryMismatch(
                        kind="top-level-test-function",
                        test_case=case,
                    )
                )

    return TestInventoryReconcileResult(
        mismatches=tuple(mismatches),
    )
