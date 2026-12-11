from dataclasses import dataclass
from typing import Literal

from gyomu_schema.schemas.python.types import DeclarationIdentity
from gyomu_schema.schemas.testing.inventory import (
    SourceInventory,
    SourceInventoryItem,
    TestCase,
    TestItem,
)

TestInventoryMismatchKind = Literal[
    "missing-test-class",
    "unknown-test-class",
    "top-level-test-function",
    "duplicate-test-class",
]


@dataclass(frozen=True)
class TestInventoryMismatch:
    kind: TestInventoryMismatchKind
    source_item: SourceInventoryItem | None = None
    test_item: TestItem | None = None
    test_case: TestCase | None = None


@dataclass(frozen=True)
class TestInventoryReconcileResult:
    mismatches: tuple[TestInventoryMismatch, ...]


def reconcile(
    existing: tuple[SourceInventory, ...],
    expected: tuple[SourceInventory, ...],
) -> TestInventoryReconcileResult:
    existing_items_by_target: dict[DeclarationIdentity, list[SourceInventoryItem]] = {}

    for inventory in existing:
        for item in inventory.items:
            existing_items_by_target.setdefault(item.target_identity, []).append(item)

    mismatches: list[TestInventoryMismatch] = []

    for inventory in expected:
        for expected_item in inventory.items:
            existing_items = existing_items_by_target.get(
                expected_item.target_identity, []
            )
            expected_file_path = expected_item.test_item.test_file_path

            matching_items = [
                item
                for item in existing_items
                if item.test_item.test_file_path == expected_file_path
            ]

            if not matching_items:
                mismatches.append(
                    TestInventoryMismatch(
                        kind="missing-test-class",
                        source_item=expected_item,
                    )
                )
                continue

            for item in existing_items:
                if item.test_item.test_file_path != expected_file_path:
                    mismatches.append(
                        TestInventoryMismatch(
                            kind="duplicate-test-class",
                            source_item=item,
                        )
                    )

    for inventory in existing:
        for item in inventory.unknown_items:
            mismatches.append(
                TestInventoryMismatch(
                    kind="unknown-test-class",
                    test_item=item,
                )
            )

        for case in inventory.unknown_cases:
            mismatches.append(
                TestInventoryMismatch(
                    kind="top-level-test-function",
                    test_case=case,
                )
            )

    return TestInventoryReconcileResult(
        mismatches=tuple(mismatches),
    )
